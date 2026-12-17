"""Test the numeric cells independently of Word's generator. Run after manuscript.py."""
from pathlib import Path
from statistics import fmean
import csv,json,re,math,hashlib
from docx import Document
from lxml import etree as ET
O=Path(__file__).resolve().parents[1]
E=O/'evidence'
M=list(csv.DictReader((E/'archive.csv').open()))
stat=json.loads((E/'statistics.json').read_text())
R=json.loads((O/'protocol.json').read_text())['scenarios']
methods=['raw','simple','savitzky_golay','constrained','pstmo']
a=M[:125]
assert all(len({v['raw'] for v in M if v['route']==x and v['planner']==p})==1
           for x in R for p in {v['planner'] for v in a})
failed=[v for v in M if v['success']=='False']
def check(folder,ver):
    d=Document(next(folder.glob('PSTMO*.docx')))
    t=[[[c.text.strip() for c in r.cells] for r in table.rows] for table in d.tables]
    assert len(t)==23
    if ver==16:
        original=Document(O.parent/'ver12'/'PSTMO_JOURNAL_VER12_FULL_MANUSCRIPT.docx')
        assert [p.text for p in d.paragraphs[:2]]==[p.text for p in original.paragraphs[:2]]
        assert d.core_properties.title==original.paragraphs[0].text.replace('\n',' ')
    mismatches=[]
    checked=[]
    def test(i,j,l):
        for k,(x,y) in enumerate(zip(t[i-1][j][1:],l,strict=True)):
            if isinstance(y,str):good=x==y
            else:
                num=x.replace('−','-').replace(',','.')
                good=abs(float(num)-y)<=.5*10**(-len(num.partition('.')[2]))+1e-10
            checked.append([i,j,k+1,x,y,good])
            if not good:mismatches.append(checked[-1])
    def val(v,key):return float(v[key])
    def mean(s,key):return fmean(val(v,key) for v in s)
    ok=lambda s:[v for v in s if v['success']=='True']
    for j,m in enumerate(methods,1):
        s=[v for v in a if v['method']==m]
        for i,rt in enumerate(R+[None]):
            b=[v for v in s if not rt or v['route']==rt]
            z=ok(b)
            row=[f'{len(z)}/{len(b)}',mean(z,'T'),mean(z,'tracking_rmse_m')*1000,mean(b,'planned_curvature_energy_1pm')]
            if not rt:test(15,j,row);continue
            test(5+2*i,j,row+[mean(b,'planned_footprint_clearance_min_m')*100])
            test(6+2*i,j,[mean(b,'planned_path_length_m'),mean(b,'planned_max_abs_curvature_1pm'),
                           mean(z,'traveled_distance_m'),mean(z,'tracking_max_error_m')*1000,mean(b,'smoothing_time_s')*1000])
        if m!='pstmo':
            pairs=[(x,y)for x in ok(a) for y in ok(s) if x['method']=='pstmo' and x['route']==y['route'] and x['planner']==y['planner']]
            test(16,j,[len(pairs)]+[fmean(val(x,k)-val(y,k) for x,y in pairs)*factor for k,factor in [
                ('T',1),('tracking_rmse_m',1000),('executed_curvature_energy_1pm',1)]])
        test(17,j,[mean(s,'planned_translation_max_abs_curvature_1pm'),mean(s,'planned_translation_curvature_energy_1pm'),
                   mean(s,'planned_point_count'),sum(int(v['marks'])for v in s)])
        test(18,j,[mean(z,'executed_curvature_energy_1pm'),mean(z,'actual_p95_abs_jerk_mps3'),
                   mean(z,'end' if ver==16 else 'final_position_error_m')*1000,mean(z,'final_yaw_error_rad')])
        test(19,j,[max(val(v,k)for v in s) for k in ['actual_max_angular_radps','actual_max_wheel_linear_mps',
            'actual_max_abs_lateral_acceleration_mps2','actual_max_abs_acceleration_mps2','actual_max_abs_angular_acceleration_radps2']])
        test(20,j,[mean(s,'smoothing_time_s')*1000 if j>1 else '—',f"{sum(v['stop']=='True'for v in s)}/25",
                   sum(float(v['collision_monitor_interventions'])for v in s),sum(float(v['planned_footprint_collision_sample_count'])for v in s)])
    for i,keys in [(21,['execution_time_s','tracking_rmse_m','executed_curvature_energy_1pm']),
                   (22,['planned_curvature_energy_1pm','actual_p95_abs_jerk_mps3','traveled_distance_m',
                        'end' if ver==16 else 'final_position_error_m','planned_footprint_clearance_min_m','smoothing_time_s'])]:
        for j,k in enumerate(keys,1):
            u=stat[k]
            f=1000 if k in ['tracking_rmse_m','end','final_position_error_m','planned_footprint_clearance_min_m','smoothing_time_s']else 1
            interval=('['+'; '.join(format(x*f,'+.3f')for x in u['ci'])+']').replace('.',',')
            row=[u['delta']*f,interval]
            if i==21:
                power=math.floor(math.log10(u['holm']))
                row.append((f"{u['holm']/10**power:.2f} × 10⁻"+'⁰¹²³⁴⁵⁶⁷⁸⁹'[-power]).replace('.',','))
            test(i,j,row)
    assert len(failed)==len(t[22])-1==9
    for j,v in enumerate(failed,1):
        r=t[22][j]
        route=f"R{1+R.index(v['route']):02d}"
        pl={'NavFnAStar':'A*','NavFnDijkstra':'Dijkstra','ThetaStar':'Theta*','SmacHybrid':'Hybrid','Smac2D':'Smac 2D'}[v['planner']]
        assert r[0]==route+' / '+pl
        status={'raw':'G','constrained':'C','pstmo':'P'}[v['method']]+' / '+('KS' if v['batch']=='matrix'else v['rep'])
        test(23,j,[status,'Vượt ngưỡng vị trí' if v['action']=='True'else 'Kết thúc trước đích',val(v,'end' if ver==16 else 'final_position_error_m')])
    print(ver,len(checked),mismatches[:8])
    assert not mismatches
    shapes=d._element.body.xpath('.//w:drawing')
    assert len(shapes)==18
    return checked,[hashlib.sha256(ET.tostring(x,method='c14n',exclusive=True)).hexdigest() for x in shapes],t[:4],d
old,x,c,_=check(O.parent/'ver15',15)
new,y,b,d=check(O,16)
assert c==b and x[:17]==y[:17] and x[-1]!=y[-1]
assert [p.text.strip()for p in d.paragraphs if p._p.xpath('./m:oMath') and p.text.strip()]==[f'({i})' for i in range(1,17)]
assert sum(p.text.startswith('Hình ') and bool(re.match(r'Hình \d+\.',p.text)) for p in d.paragraphs)==18
(E/'tables.json').write_text(json.dumps(dict(config=b,checks=len(new),changes=[[i[:4],j[3]]for i,j in zip(old,new)if i[3]!=j[3]],
    v16=new,ver15_drawings=x,ver16_drawings=y),ensure_ascii=False,indent=1)+'\n')
