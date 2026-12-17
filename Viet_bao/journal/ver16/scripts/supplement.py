"""Validate protocol, pairing, observed action and metrics for both independent supplements."""
from pathlib import Path
import json,csv,sys,hashlib,re
from statistics import fmean
from collections import Counter
import validate as v
from statistics16 import series
E=v.E
archive=list(csv.DictReader((E/'archive.csv').open()))
def val(a,k):return float(a[k])
def ok(a):return str(a['success'])=='True'
keys=['T','tracking_rmse_m','end','planned_footprint_clearance_min_m','executed_curvature_energy_1pm','settle','smoothing_time_s']
def contrast(groups):
    good=[g for g in groups if g]
    summary=dict(blocks=len(good),pairs=sum(map(len,good)))
    if good:
        for k in keys:
            diffs=[fmean(val(a,k)-val(b,k)for a,b in g)for g in good]
            summary[k]=dict(delta=fmean(diffs),decrease=sum(d<-1e-12 for d in diffs))
    return summary
def summary(data):
    return dict(count=len(data),success=sum(ok(a)for a in data),
                fresh=sum(str(a['three'])=='True'for a in data),failures=[a['source']for a in data if not ok(a)])
def simple(base):
    s=list(csv.DictReader((E/'simple.csv').open()))
    assert len(s)==125 and not json.loads((E/'simple_issues.json').read_text())
    reps=[a for a in archive if a['batch']=='repeat' and a['method']=='pstmo']
    replacements=list(csv.DictReader((E/'theta.csv').open()))
    assert len(replacements)==20 and not json.loads((E/'theta_issues.json').read_text())
    key=lambda a:(a['route'],a['planner'],a['rep'])
    repl={key(a):a for a in replacements}
    assert len(repl)==20
    new={key(a):a for a in s}
    wrong={key(a)for a in reps if a['raw']!=new[key(a)]['raw']}
    assert wrong==set(repl)
    groups=series(s+[repl.get(key(a),a)for a in reps],c='simple')
    same=[g for g in groups if g and g[0][0]['batch']=='theta']
    hist=[g for g in groups if g and g[0][0]['batch']=='repeat']
    assert len(same)+len(hist)<=25
    return dict(simple=summary(s),replacement=summary(replacements),
                historical_match=contrast(hist),fresh_match=contrast(same),
                combined_exploratory=contrast(groups),
                retries=sum(json.loads((v.R/r['source']).read_text())['infrastructure_attempt_count']>1 for r in s),
                interrupted=len(json.loads((base/'study_manifest.json').read_text())['interrupted_attempts']))
def pilot(base):
    table={}
    v.issues=[]
    part='--partial' in sys.argv
    for job in json.loads((base/'plan.json').read_text())['jobs']:
        folder=base/job['key']
        closed=(folder/'run.json').exists()
        if not closed and job['key'] not in {'R02_Smac2D_equal','R02_ThetaStar_equal','R03_NavFnAStar_dp','R03_NavFnAStar_equal','R04_Smac2D_dp','R05_NavFnDijkstra_dp','R05_NavFnDijkstra_equal','R05_Smac2D_dp'}:
            if part:continue
            raise ValueError(folder)
        mode=job['mode']
        method='constrained' if mode=='constrained' else 'pstmo'
        path=folder/job['route']/(job['route']+'_'+method+'.json')
        d=json.loads(path.read_text())
        assert d['settling_protocol']=='three_new_ground_truth_stamps_v2'
        r=v.process(path,'pilot')
        assert d['planner']==job['planner'] and d['scenario']==job['route'] and d['method']==method
        old=next(a for a in archive if a['batch']=='repeat' and a['method']==method and a['route']==r['route'] and a['planner']==r['planner'])
        r['finalized']=closed
        if closed:assert old['config']==r['config']
        else:assert not r['config'] and 'repetition' not in d
        r['same_archive_raw']=old['raw']==r['raw']
        if r['stop']:assert r['three']
        if method=='pstmo':
            text=path.with_suffix('.log').read_text(errors='replace')
            markers=re.findall(r'PILOT16 policy=(\w+) states=(\d+)',text)
            assert markers and markers[-1][0]==mode
            if r['same_archive_raw']:assert markers[-1][1]==''.join(map(str,job['states'])),(job,markers)
            r['observed_states']=markers[-1][1]
        else:r['observed_states']=''
        r.update(policy=mode,reference=d['selected_path_sha256'],attempts=d.get('infrastructure_attempt_count'))
        table.setdefault(job['key'].rsplit('_',1)[0],{})[mode]=r
    assert not v.issues,v.issues[:3]
    out={}
    for m in ['dp','equal','greedy','constrained']:
        t=[g[m]for g in table.values()if m in g]
        out[m]=summary(t)
        out[m]['finalized']=summary([r for r in t if r['finalized']])
        if m=='dp':continue
        pairs=[(g['dp'],g[m])for g in table.values()if 'dp'in g and m in g]
        out[m]['all_traces']=len(pairs)
        assert all(a['raw']==b['raw'] for a,b in pairs)
        out[m]['sensitivity_with_provisional']=contrast([[(a,b)]for a,b in pairs if ok(a) and ok(b)])
        pairs=[(a,b) for a,b in pairs if a['finalized'] and b['finalized']]
        assert all(a['config']==b['config'] and a['raw']==b['raw'] for a,b in pairs)
        both=[(a,b)for a,b in pairs if ok(a) and ok(b)]
        out[m].update(paired_attempts=len(pairs),dp_minus=contrast([[x]for x in both]))
        if m in ['greedy','equal']:
            for label,same in [('same',True),('changed',False)]:
                out[m][label]=contrast([[(a,b)]for a,b in both if (a['reference']==b['reference'])==same])
    records=[r for g in table.values()for r in g.values()]
    out['different_archive_raw']=[k for k,g in table.items() if not next(iter(g.values()))['same_archive_raw']]
    out['retries']=sum((r['attempts'] or 0)>1 for r in records)
    out['provisional']=[r['source'] for r in records if not r['finalized']]
    out['checks']=sum(r['check_count'] for r in records)
    if not part:
        assert len(records)==59
        with (E/'pilot.csv').open('w')as f:
            writer=csv.DictWriter(f,lineterminator='\n',fieldnames=list(records[0]))
            writer.writeheader();writer.writerows(records)
    return out
if __name__=='__main__':
    name=sys.argv[1]
    data={'pilot':pilot,'simple':simple}[name](Path(sys.argv[2]).resolve())
    if '--partial' not in sys.argv:
        (E/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(data,ensure_ascii=False))
