"""Paired block estimands, exact/Monte Carlo checks and threshold sensitivity."""
import csv,json,sys,math
from collections import Counter
from pathlib import Path
from statistics import fmean
import numpy as np
from scipy import stats
O=Path(__file__).resolve().parents[1]
R=O.parents[2]
E=O/'evidence'
sys.path.insert(0,str(R/'tools'))
import analyze_journal_repeatability as ref
D=ref.DEFAULT_COHORT
meta=json.loads((D/'study_manifest.json').read_text())
old=json.loads((D/'analysis/aggregate.json').read_text())
rows=list(csv.DictReader((E/'archive.csv').open()))
def save(name,x):
    (E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=float,allow_nan=False)+'\n')
def series(data,p='pstmo',c='constrained',reps=5):
    pairs=[]
    for rt in meta['scenarios']:
        for pl in meta['planners']:
            group=[]
            for i in range(1,reps+1):
                r=[x for x in data if (x['route'],x['planner'],x['rep'])==(rt,pl,str(i))]
                a,b=[[v for v in r if v['method']==m] for m in (p,c)]
                assert len(a)==len(b)==1
                a,b=a[0],b[0]
                assert a['config']==b['config']
                if a.get('missing') and a['success']=='False' and a['batch']=='theta':
                    assert not a['raw']
                    continue
                assert a['raw']==b['raw']
                if a['success']==b['success']=='True':group.append((a,b))
            pairs.append(group)
    return pairs
def stats16(data):
    pairs=series(data)
    assert sum(map(len,pairs))==118 and all(pairs)
    def metric(k):
        ab=np.array([[fmean(float(r[i][k]) for r in g) for i in [0,1]] for g in pairs])
        d=np.array([fmean(float(a[k])-float(b[k]) for a,b in g) for g in pairs])
        return dict(P=fmean(ab[:,0]),C=fmean(ab[:,1]),delta=fmean(d),declines=int(sum(d<-1e-12))),d
    keys=list(ref.METRICS)+['end','settle','controller','near_0','slow_0','mid_0','fast_0','turn_0','abs_v_0','tv_0','drops_0','spin_0','spin_time_0','duration_0','wait_0']
    out={}
    groups={}
    for i,k in enumerate(keys):
        s,x=metric(k)
        out[k]=s
        groups[k]=x
        if k in ref.METRICS or k=='end':
            j=keys.index('final_position_error_m') if k=='end' else i
            s['ci']=ref.bootstrap_mean_ci(list(x),20261011+j)
            s['p']=ref.wilcoxon_pvalue(x)
            if k!='end':
                b=old['metrics'][k]
                assert abs(s['delta']-b['mean_block_difference_pstmo_minus_constrained'])<1e-10,k
                assert np.allclose(s['ci'],b['mean_block_difference_bootstrap_95_ci'],rtol=0,atol=1e-10),k
            if i<3:
                # Independent sign enumeration via integer counts of rank subsets.
                ranks=stats.rankdata(abs(x))
                assert len(set(ranks))==25 and all(x!=0)
                counts=np.array([1],dtype=np.int64)
                for rank in ranks.astype(int):
                    counts=np.pad(counts,(0,rank))+np.pad(counts,(rank,0))
                w=int(min(sum(ranks[x<0]),sum(ranks[x>0])))
                s['sign_enum_p']=float(sum(counts[:w+1])/2**24)
                assert abs(s['sign_enum_p']-s['p'])<1e-10
                s['leave_route_out']=[np.delete(x.reshape(5,5),ii,0).mean() for ii in range(5)]
                s['route_means']=x.reshape(5,5).mean(axis=1).tolist()
    for k,v in ref.holm_adjust({k:out[k]['p'] for k in keys[:3]}).items():
        assert abs(old['metrics'][k]['holm_adjusted_p_primary_family']-v)<1e-9
        out[k]['holm']=v
    d=groups[keys[0]]
    for k in ['traveled_distance_m',keys[2],'turn_0','near_0','abs_v_0','slow_0','fast_0','settle','controller']:
        out[k]['rho_T']=stats.spearmanr(d,groups[k])[0]
    out['directions']=Counter(''.join('-' if x<0 else '+' if x>0 else '0' for x in t)
        for t in zip(d,groups[keys[1]],groups[keys[8]]))
    out['passes']=Counter(x['method'] for x in data if x['success']=='True')
    out['mcnemar']=ref.exact_mcnemar(out['passes']['pstmo']-118,out['passes']['constrained']-118)
    out['sensitivity']=[]
    for i in range(17):
        z={k:metric(k+'_'+str(i))[0]['delta'] for k in ('near','slow','fast','turn','spin','drops','mid')}
        z['matched']=sum(float(r[f'matched_{i}']) for r in data)
        out['sensitivity'].append(z)
    out['markers']=[(x['source'],x['marks'],x['matched_0'],x['spin_0']) for x in data if float(x['marks'])]
    return out
if __name__=='__main__':
    out=stats16([r for r in rows if r['batch']=='repeat'])
    for batch in ['matrix','repeat']:
        s=[r for r in rows if r['batch']==batch]
        errors=[abs(float(r['end'])-float(r['final_position_error_m'])) for r in s]
        out[batch]=dict(count=len(s), checks=sum(int(r['check_count']) for r in s), fresh=sum(r['three']=='True' for r in s),
                        distinct=len(set(r['raw'] for r in s)),changed=sum(v>1e-10 for v in errors),max_error=max(errors),
                        thresholds_changed=sum((float(r['end'])<=.1)!=(float(r['final_position_error_m'])<=.1) for r in s))
    save('statistics.json',out)
    for k,s in out.items():
        print(k,str(s)[:152])
