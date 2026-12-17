"""Single-run common-support evaluation. Each job has its own directory and ROS domain."""
from pathlib import Path
import argparse,concurrent.futures as futures,datetime as dt,sys,os,subprocess as sp,json,shutil,hashlib
from ament_index_python.packages import get_package_prefix
from adaptive_pivot_g2_benchmark import execution_trial as trial
S=Path(__file__).resolve().parent
R=S.parents[3]
E=S.parent/'evidence'
gettime=lambda:dt.datetime.now(dt.timezone.utc).isoformat()
routes=json.loads((S.parent/'protocol.json').read_text())['scenarios']
graphs=json.loads((E/'graphs.json').read_text())
# Constrained sentinels: one set per route. No optimization over simulation results.
control={'R01_ThetaStar','R02_SmacHybrid','R03_SmacHybrid','R04_NavFnAStar','R05_SmacHybrid'}
queue=[]
for g in sorted(graphs,key=lambda a:(not a['modes']['greedy']['ok'],a['id'] not in control,a['id'])):
    rt,pl=g['id'].split('_')
    methods=['dp','equal']
    if g['modes']['greedy']['ok']: methods.append('greedy')
    if g['id'] in control:methods.append('constrained')
    for m in methods:
        queue.append(dict(key=g['id']+'_'+m,route=routes[int(rt[1:])-1],planner=pl,mode=m,
                          states=g['modes'].get(m,{}).get('choice',[])))
assert len(queue)==59
args=argparse.ArgumentParser()
args.add_argument('output',type=Path)
args.add_argument('overlay',type=Path)
args.add_argument('--start',type=int,default=0)
args.add_argument('--end',type=int,default=len(queue))
args.add_argument('--workers',type=int,default=4,choices=[1,2,3,4])
a=args.parse_args()
folder=a.output.resolve()
root=a.overlay.resolve()
assert str(trial.__file__).startswith(str(root/'install'))
for name in ['adaptive_pivot_g2_nav2','adaptive_pivot_g2_benchmark']:
    assert Path(get_package_prefix(name))==root/'install'/name
folder.mkdir(exist_ok=True,parents=True)
for file in [root/'sources.json',S/'pilot_overlay.py',S/'replay.cpp',S/'run_pilot.py']:
    dest=folder/file.name
    if dest.exists():assert dest.read_bytes()==file.read_bytes()
    else:shutil.copyfile(file,dest)
manifest=folder/'plan.json'
if manifest.exists():assert queue==json.loads(manifest.read_text())['jobs']
else:
    manifest.write_text(json.dumps(dict(start=gettime(),head=sp.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        jobs=queue,protocol='three_new_ground_truth_stamps_v2',overlay_sha256=hashlib.sha256((root/'sources.json').read_bytes()).hexdigest()),indent=2)+'\n')
def run(i):
    j=queue[i]
    job=folder/j['key']
    job.mkdir(exist_ok=False)
    method='constrained' if j['mode']=='constrained' else 'pstmo'
    env=dict(os.environ,PSTMO_V16_SELECTOR=j['mode'] if method=='pstmo' else 'dp')
    command=[sys.executable,str(R/'tools/run_cross_aisle_study.py'),j['route'],str(30+i),
             str(job),'--planners',j['planner'],'--methods',method,'--repetitions','1']
    started=gettime()
    with (job/'launch.txt').open('w')as log:
        result=sp.run(command,env=env,stdout=log,stderr=sp.STDOUT,cwd=R)
    (job/'run.json').write_text(json.dumps(dict(start=started,end=gettime(),code=result.returncode,
            domain=30+i,selector=env['PSTMO_V16_SELECTOR']),indent=2)+'\n')
    print(i,j['key'],result.returncode,flush=True)
    if result.returncode:raise RuntimeError(str(job))
with futures.ThreadPoolExecutor(a.workers) as pool:list(pool.map(run,range(a.start,a.end)))
