"""Recompute archived evidence from unsmoothed Gazebo traces, do not modify any input."""
import csv, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
from statistics import fmean
import numpy as np
from PIL import Image
from nav_msgs.msg import OccupancyGrid, Path as Msg
from geometry_msgs.msg import PoseStamped
from adaptive_pivot_g2_benchmark.batch_benchmark import _path_hash
from adaptive_pivot_g2_benchmark.compare_paths import (
    calculate_path_metrics, calculate_maneuver_metrics, calculate_tracking_metrics,
    condition_trajectory_for_metrics)
from adaptive_pivot_g2_benchmark.velocity_metrics import calculate_velocity_metrics
from adaptive_pivot_g2_benchmark.clearance_metrics import calculate_footprint_clearance

O=Path(__file__).resolve().parents[1]
R=O.parents[2]
E=O/'evidence'
H=R/'docs/warehouse_cross_aisles_5_routes'
D=R/'results/pstmo_journal_repeatability_20261011'
protocol=json.loads((O/'protocol.json').read_text())
grid=OccupancyGrid()
grid.info.width,grid.info.height=240,160
grid.info.resolution=float(np.float32(.05))
grid.info.origin.position.x,grid.info.origin.position.y=-6.,-4.
grid.info.origin.orientation.w=1.
img=np.asarray(Image.open(R/'src/vacuum_robot_gazebo/maps/warehouse_cross_aisles.pgm'))
grid.data=np.where(img[::-1]<100,100,0).flatten().tolist()
cache={}
def planned(poses):
    key=hashlib.sha256(json.dumps(poses).encode()).hexdigest()
    if key in cache:return cache[key]
    path=Msg()
    for x,y,a in poses:
        q=PoseStamped()
        q.pose.position.x,q.pose.position.y=float(x),float(y)
        q.pose.orientation.z,q.pose.orientation.w=math.sin(a/2),math.cos(a/2)
        path.poses.append(q)
    metrics=calculate_path_metrics([p[:2] for p in poses])
    metrics.update(calculate_maneuver_metrics(path))
    metrics.update(calculate_footprint_clearance(path,grid))
    cache[key]={'planned_'+k:v for k,v in metrics.items()}
    return cache[key]

def motion(a,marks,thresholds):
    stop,lo,hi,turn,duration,drop,radius=thresholds
    dt=np.diff(a[:,0])
    assert np.all(dt>=0)
    v,w=abs(a[:-1,4]),abs(a[:-1,5])
    still=v<=stop
    turning=w>=turn
    slow=(v>stop)&(v<lo)
    fast=v>=hi
    episode=still&turning
    edges=np.diff(np.r_[0,episode,0].astype(int))
    distances=[]
    for i,j in zip(np.where(edges==1)[0],np.where(edges==-1)[0]):
        if sum(dt[i:j])>=duration: distances.append([min(np.hypot(a[i:j,1]-x,a[i:j,2]-y)) for x,y in marks])
    peak=trough=v[0]
    ready=True
    drops=0
    for speed in v:
        if ready:
            peak=max(peak,speed)
            if peak-speed>=drop:
                ready=False; trough=speed; drops+=1
        else:
            trough=min(trough,speed)
            if speed-trough>=drop:ready=True;peak=speed
    return dict(near=dt[still].sum(),slow=dt[slow].sum(),mid=dt[(v>=lo)&(v<hi)].sum(),
                fast=dt[fast].sum(),turn=dt[turning].sum(),abs_v=dt@v/dt.sum(),
                tv=float(abs(np.diff(a[:,5])).sum()),drops=drops,spin=len(distances),
                spin_time=dt[episode].sum(),matched=sum(any(d[j]<=radius for d in distances) for j in range(len(marks))),
                duration=dt.sum(),wait=dt[still&~turning].sum())
def process(path,tag):
    d=json.loads(path.read_text())
    if 'ground_truth_state_trace' not in d and tag=='theta':
        assert not d['success'] and 'code=500' in d['error']
        assert 'Costmap is not available' in path.with_suffix('.log').read_text()
        return dict(batch=tag,source=str(path.relative_to(R)),sha=hashlib.sha256(path.read_bytes()).hexdigest(),
                    generated=d['generated_at_utc'],route=d['scenario'],planner=d['planner'],method=d['method'],
                    rep=d['repetition'],success=False,config=d['configuration_sha256'],raw='',check_count=0,
                    missing='costmap unavailable before smoothing')
    tr=np.array(d['ground_truth_state_trace'])
    poses=d['selected_path_poses']
    xy=d['selected_path_xy']
    assert _path_hash(xy)==d['selected_path_sha256']
    assert [p[:2] for p in poses]==xy
    pts=[]
    for _,x,y,*_ in tr:
        if not pts or math.dist(pts[-1],(x,y))>=1e-4:pts.append((x,y))
    executed=condition_trajectory_for_metrics(pts)
    assert np.allclose(executed,d['executed_path_xy'],rtol=0,atol=1e-10)
    calc=planned(poses).copy()
    calc.update({'executed_'+k:v for k,v in calculate_path_metrics(executed).items()})
    calc.update(calculate_tracking_metrics(executed,xy))
    calc.update({'actual_'+k.replace('command_',''):v for k,v in calculate_velocity_metrics(tr[:,[0,4,5]]).items()})
    calc['traveled_distance_m']=sum(math.dist(x,y) for x,y in zip(pts,pts[1:]))
    calc['execution_time_s']=d['controller_action_time_s']+d['physical_settle_time_s']
    goal=d['goal']
    final=math.dist(tr[-1,1:3],goal[:2])
    calc['final_yaw_error_rad']=abs(math.remainder(tr[-1,3]-goal[2],2*math.pi))
    reached=final<=d['ground_truth_position_tolerance_m'] and calc['final_yaw_error_rad']<=d['ground_truth_yaw_tolerance_rad']
    assert reached==d['ground_truth_goal_reached']
    settled=d['physically_settled']
    action=d['controller_status']==4 and d['controller_error_code']==0
    assert d['success']==(action and reached and settled)
    if 'settling_protocol' in d:
        calc['final_position_error_m']=final
    for k,x in calc.items():
        if k not in d: continue
        if abs(d[k]-x)>1e-8: issues.append([str(path.relative_to(R)),k,d[k],x])
    marks=[(q[0],q[1]) for p,q in zip(poses,poses[1:]) if math.dist(q[:2],p[:2])<=1e-4 and abs(math.remainder(p[2]-q[2],math.tau))>=math.radians(5)]
    assert len(marks)==d['planned_pivot_marker_count']
    prim=protocol['primary']
    cases=[prim]+protocol['sensitivity']
    for lohi in protocol['sensitivity']:
        for k,t in enumerate(lohi):cases.append(prim[:k]+[t]+prim[k+1:])
    z=tr[-3:]
    fresh=np.all(np.diff(z[:,0])>0) and np.all((abs(z[:,4])<=.01)&(abs(z[:,5])<=.02))
    row=dict(batch=tag,source=str(path.relative_to(R)),sha=hashlib.sha256(path.read_bytes()).hexdigest(),
             generated=d['generated_at_utc'],route=d['scenario'],planner=d['planner'],method=d['method'],
             rep=d.get('repetition',1),success=d['success'],config=d.get('configuration_sha256','') if tag=='pilot' else d['configuration_sha256'],raw=d['raw_path_sha256'],
             end=final,three=bool(fresh),stop=settled,action=action,marks=len(marks),
             T=d['execution_time_s'],controller=d['controller_action_time_s'],settle=d['physical_settle_time_s'],
             smoothing_time_s=d['smoothing_time_s'],collision_monitor_interventions=d['collision_monitor_interventions'],
             check_count=len(set(calc)&d.keys()),**{k:float(v) for k,v in calc.items() if k in d})
    for i,c in enumerate(cases if tag=='repeat' else cases[:1]):
        row.update({f'{k}_{i}':v for k,v in motion(tr,marks,c).items()})
    return row
if __name__=='__main__':
    issues=[]
    if len(sys.argv)>1:
        tag=sys.argv[1]
        files=[(tag,p) for p in sorted((R/sys.argv[2]).glob('*/*/*_r??.json'))]
        assert files
    else:
        tag='archive'
        hashes={r['path']:r['sha256'] for r in json.loads((H/'audit_manifest.json').read_text())['files']}
        matrix=list(csv.DictReader((H/'all_125_trials.csv').open(encoding='utf-8-sig')))
        files=[('matrix',R/r['source']) for r in matrix]
        assert all(hashlib.sha256(p.read_bytes()).hexdigest()==hashes[str(p.relative_to(R))] for _,p in files)
        files.extend(('repeat',p) for p in sorted(D.glob('*/*/*_r??.json')))
        assert len(files)==375
    records=[]
    for i,(batch,p) in enumerate(files):
        records.append(process(p,batch))
        if i%25==0:print(i,len(issues),issues[:1],flush=True)
    with (E/(tag+'.csv')).open('w') as f:
        writer=csv.DictWriter(f,lineterminator="\n",fieldnames=list(dict.fromkeys(k for r in records for k in r)))
        writer.writeheader();writer.writerows(records)
    (E/(tag+'_issues.json')).write_text(json.dumps(issues,indent=2,default=float))
    print(len(records),Counter(i[1] for i in issues))
