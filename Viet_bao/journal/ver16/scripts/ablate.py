"""Compare native policies with independent enumeration, historical paths and diagnostics."""
import csv,sys,json,math,itertools,gzip
from collections import Counter
from pathlib import Path
from statistics import fmean,median
import numpy as np
O=Path(__file__).resolve().parents[1]
E=O/'evidence'
R=O.parents[2]
rows=list(csv.DictReader((E/'archive.csv').open()))
routes=json.loads((O/'protocol.json').read_text())['scenarios']
def load(path):
    return {(a['mode'],a['id']):a for a in map(json.loads,open(path))}
before,after=map(load,sys.argv[1:3])
assert before.keys()==after.keys() and len(before)==350
for d in (before,after):
    for a in d.values():
        a.pop('selector_us',None)
        for k in ('runtime_s','los_runtime_s'):a.get('diag',{}).pop(k,None)
assert before==after
timed=load(sys.argv[1])
out={'equivalent_cases':len(before)}
summ=Counter()
scores=[]
eqs=Counter()
conflicts=[]
detail=[]
for (mode,key),a in before.items():
    if mode!='dp':continue
    g=a['states']
    assert all(before[m,key]['states']==g for m in ('greedy','equal','nopivot','cheap_pivot'))
    def fits(seq,i):
        return g[i][seq[i]]['d']+g[i+1][seq[i+1]]['d']+a['margin'][i]<=a['L'][i]+1e-12
    seqs=itertools.product(*(range(len(layer)) for layer in g))
    options=[(sum(layer[j]['cost'] for j,layer in zip(s,g)),s) for s in seqs
             if all(fits(s,k) for k in range(len(g)-1))]
    best=min(options)
    assert abs(best[0]-a['J'])<1e-12
    independent=[min(range(len(l)),key=lambda j:l[j]['cost']) for l in g]
    hits=sum(not fits(independent,i) for i in range(len(g)-1))
    conflicts.append(hits)
    if hits:summ['inputs_conflicting']+=1
    summ['enumerated']+=math.prod(map(len,g))
    summ['compatible_sequences']+=len(options)
    summ['edges']+=sum(len(l)*len(r) for l,r in zip(g,g[1:]))
    for layer,i,j in zip(g,a['choice'],independent):
        summ['different_from_local']+=i!=j
        summ['different_trim_from_local']+=layer[i]['d']!=layer[j]['d']
        for state in layer:
            if 'E' not in state: continue
            scores.append([.15*min(1,state['peak']/252),.1*min(1,state['omega']/.8),.75*state['E']/(1+state['E'])])
            assert abs(sum(scores[-1])-state['cost'])<1e-12
    for k in ['evaluations','valid_candidates','competitive_candidates','dp_states','g2_transitions','pivots','pass_through_corners','compatible_edges','coarse_shape_evaluations','recovery_shape_evaluations','refinement_shape_evaluations']:
        summ[k]+=a['diag'][k]
    for x in a['windows']:
        summ['finite_pivot']+=x[4] is not None
        summ['branch_open']+=x[6]
        summ['finite_window_candidates']+=x[5]
    summ.update(a['rejects'])
    rt,planner=key.split('_')
    for row in rows:
        if row['planner']!=planner or row['method']!='pstmo' or row['route']!=routes[int(rt[-1])-1]:continue
        path=R/row['source']
        j=json.loads(path.read_text())
        same=np.allclose(a['xy'],j['selected_path_xy'],atol=1e-9,rtol=0)
        eqs[row['batch']+'_xy']+=bool(same)
        if row['batch']=='matrix':continue
        diag=json.loads(path.with_suffix('.diagnostics.json').read_text())['events'][-1]
        assert diag['final_invariants_verified'] and diag['pipeline_execution_count']==1
        assert diag['search_mode']=='hierarchical_alpha_two_trim' and diag['preprocessing_mode']=='condition_only'
        for k in ['dp_states','compatible_edges','pivots','g2_transitions','evaluations','valid_candidates','competitive_candidates']:
            eqs['archive_'+k]+=diag[k]
        layers=diag['corner_search']
        eqs['pairs']+=sum(l['states']*r['states'] for l,r in zip(layers,layers[1:]))
        for k in ['states','selected_trim','selected_control_fraction','selected_score','pivot_safe','safe_feasible']:
            eqs['match_'+k]+=all(l[k]==r[k] for l,r in zip(layers,a['diag']['corner_search'],strict=True))
        if key=='R01_ThetaStar' and int(row['rep'])==1:
            out['R01']={'margin':diag['segment_margin'],'corners':layers[:2],
                        'L_from_coordinates':math.dist(*[(l['x'],l['y']) for l in layers[:2]]),
                        'graph_L':a['L'][0],'graph_trim':g[0][a['choice'][0]]['d']}
    detail.append(dict(id=key,conflicts=hits,graph=g,choice=a['choice'],lengths=a['L'],margins=a['margin'],windows=a['windows'],
                       feasible_chains=len(options),modes={m:dict(ok=v['ok'],J=v['J'],choice=v['choice'],selector_us=timed[m,k]['selector_us']) for (m,k),v in before.items() if k==key}))
summ['conflicts']=sum(conflicts)
out.update(summary=summ,history=eqs,score_means=np.mean(scores,axis=0).tolist(),
           score_std=np.std(scores,axis=0).tolist(),risk_saturated=sum(s[0]>=.15 for s in scores))
out['modes']={}
for m in dict.fromkeys(m for m,k in before):
    trials=[v for (mode,k),v in before.items() if mode==m]
    valid=[v for v in trials if v['ok']]
    change=trim=cases=pivots=0
    for v in valid:
        j=before['dp',v['id']]
        delta=[(g[i]['d'],g[i].get('alpha'),g[i]['pivot']) for g,i in zip(v['states'],v['choice'])]
        base=[(g[i]['d'],g[i].get('alpha'),g[i]['pivot']) for g,i in zip(j['states'],j['choice'])]
        change+=sum(x!=y for x,y in zip(delta,base))
        trim+=sum(x[0]!=y[0] for x,y in zip(delta,base))
        cases+=delta!=base
        pivots+=sum(x[2] for x in delta)
    out['modes'][m]=dict(ok=len(valid),J=sum(x['J'] for x in valid),
        DP_on_same=sum(before['dp',x['id']]['J'] for x in valid),
        pivots=pivots,paths_changed=cases,states_changed=change,trims_changed=trim,
        median_us=median(timed[m,k]['selector_us'] for mode,k in before if m==mode),
        missing=[x['id'] for x in trials if not x['ok']],
        final_rejects=sum(not v['ok'] and bool(v['choice']) for v in trials))
out['infinite_pivot_cases']=[(a['id'],i,w) for (m,k),a in before.items() if m=='dp' for i,w in enumerate(a['windows']) if w[4] is None]
(E/'graphs.json').write_text(json.dumps(detail,ensure_ascii=False,indent=1)+'\n')
(E/'ablation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(summ,eqs)
for k,d in out['modes'].items():print(k,d['ok'],round(d['J'],4),round(d['DP_on_same'],4),d['pivots'],d['paths_changed'],d['states_changed'],d['trims_changed'],round(d['median_us'],3))
