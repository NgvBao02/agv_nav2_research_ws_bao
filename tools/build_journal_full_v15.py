"""Redraw the 18 ver12 journal figures as editable Word groups on the ver13 text."""
import argparse
import csv
import json
import re
from io import BytesIO
from copy import deepcopy
from math import atan2, ceil, cos, degrees, hypot, log10, pi, radians, sin
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile
import numpy as np
from lxml import etree as ET

import build_journal_full_v14 as prev
from build_journal_full_v14 import (ROOT, BASE, SRC, WAREHOUSE, BLOCKS, MAP, NS,
    Figure, tag, digest, xml, body_text, bezier, tick, INK, BLUE, RED, GRAY, LIGHT)

OUT = BASE.parent / 'ver15'
DOC = OUT / 'PSTMO_JOURNAL_VER15_FULL_MANUSCRIPT.docx'
AUDIT = OUT / 'verification.json'
V12 = BASE.parent / 'ver12/PSTMO_JOURNAL_VER12_FULL_MANUSCRIPT.docx'
METHODS = ['raw','simple','savitzky_golay','constrained','pstmo']
LABELS = ['Gốc','Simple','SG','Constrained','PSTMO']
COLORS = [INK,'986A10','697A93','247F76','B0341C']
DASHES = ['lgDash','dash','dot','dashDot',None]
PLANNERS = ['NavFnAStar','NavFnDijkstra','ThetaStar','Smac2D','SmacHybrid']
SHORT = ['A*','Dijkstra','Theta*','Smac 2D','Hybrid']
ROUTES = [f'R{i:02}' for i in range(1,6)]
T,E,K = 'execution_time_s','tracking_rmse_m','planned_curvature_energy_1pm'
WHITE = 'FFFFFF'


class Drawing(Figure):
    def label(self,x,y,value,width,size=8,italic=False,color=INK,align='center'):
        super().label(x,y,value,width,size,italic,color,align)
        if value in ('xA','yA','xB','yB','θA','θB','vL','vR','xR','yR','OR'):
            run = self.group[-1].find('.//w:r',NS)
            suffix=deepcopy(run)
            run.find('w:t',NS).text=value[0]
            suffix.find('w:t',NS).text=value[1]
            prev.word(suffix.find('w:rPr',NS),'vertAlign','subscript')
            run.addnext(suffix)


def project(p, angle, length):
    return (p[0]+length*cos(angle),p[1]-length*sin(angle))


def arc(f, center, r, start, end, col=INK):
    pts=[project(center, a, r) for a in np.linspace(start,end,51)]
    f.line(pts,col,.55)
    f.arrow(pts[-2],pts[-1],col,.55,scale=3)


def frames(f, x, y, right, top):
    f.arrow((x,y),(right,y),lw=.65,scale=4)
    f.arrow((x,y),(x,top),lw=.65,scale=4)
    for xx,yy,txt in [(x-7,y+6,'O'),(right+6,y,'x'),(x-8,top+3,'y')]:
        f.label(xx,yy,txt,12,9,True)


def dimension(f, a, b, normal, distance, text, width):
    c,d = (project(pt,normal,distance) for pt in [a,b])
    for pt in [a,b]:
        f.line([project(pt,normal,22 if distance==43 else 2),project(pt,normal,distance+3)],GRAY,.4)
    f.arrow(c,d,GRAY,.55,both=True,scale=3)
    mid = ((c[0]+d[0])/2,(c[1]+d[1])/2)
    f.label(*project(mid,normal,19 if text=="0,34 m" else 9),text,width,8.5,True)


def pipeline():
    f=Drawing(1,194,'Luồng xử lý PSTMO trong Nav2')
    def box(x,y,w,first,second=None,accent=False):
        f.shape(first,x,y,w,28,color=BLUE if accent else INK,lw=.65,face='F0F5F8' if accent else WHITE)
        f.label(x+w/2,y+(9 if second else 14),first,w-2,8.5,color=BLUE if accent else INK)
        if second:
            f.label(x+w/2,y+20,second,w-2,8)
    box(4,4,105,'Bộ lập kế hoạch','Đường gốc Q')
    box(127,4,105,'Bản đồ chi phí','Hình bao và giới hạn')
    f.line([(2,44),(234,44),(234,145),(2,145),(2,44)],GRAY,.55,'dash')
    for x in [56.5,179.5]:
        f.arrow((x,32),(x,54))
    box(7,54,99,'Tiền xử lý','Xác định các góc')
    box(130,54,99,'Tạo phương án','Bézier hoặc quay')
    box(130,106,99,'Sàng lọc','Giới hạn và chi phí')
    box(7,106,99,'Quy hoạch động','Ghép và kiểm tra cuối',True)
    f.arrow((106,68),(130,68))
    f.arrow((179.5,82),(179.5,106))
    f.arrow((130,120),(106,120))
    f.label(57,94,'PSTMO',64,9,True,color=BLUE)
    f.arrow((56.5,134),(56.5,162))
    f.label(98,153,'Đường tham chiếu',75,8,True)
    box(4,162,105,'RPP và giới hạn lệnh','Vận tốc v, ω')
    box(127,162,105,'Robot trong Gazebo','Quỹ đạo thực thi')
    f.arrow((109,176),(127,176))
    return f


def curve():
    f=Drawing(2,239,'Hướng tiếp tuyến, góc chuyển hướng và đa giác điều khiển của Bézier bậc năm')
    a,b = radians(27), radians(117)
    c=(155,133)
    d=113
    pts=[project(c,a,-d*s) for s in (1,.7,.4)]+[project(c,b,d*s) for s in (.4,.7,1)]
    A,B=pts[0],pts[-1]
    frames(f,20,219,221,9)
    for pt,sub in [(A,'A'),(B,'B')]:
        f.line([(20,pt[1]),pt,(pt[0],219)],'999FA3',.45,'dash')
        f.label(10,pt[1],'y'+sub,18,8,True)
        f.label(pt[0],228,'x'+sub,20,8,True)
    f.line([A,c,B],GRAY,.55,'dash')
    f.line(pts,GRAY,.55,'lgDash')
    f.line([bezier(pts,k/160) for k in range(161)],INK,1.25,name='r(t)')
    f.arrow(bezier(pts,.484),bezier(pts,.508),INK,.85,scale=5)
    f.arrow(project(A,a,-29),project(A,a,-2.1),lw=.9,scale=4)
    f.arrow(B,project(B,b,25),lw=.9,scale=4)
    f.label(33,175,'u',12,9,True)
    f.label(83,16,'w',15,9,True)
    f.line([A,project(A,0,52)],GRAY,.45)
    f.line([B,project(B,0,50)],GRAY,.45)
    arc(f,A,24,0,a,BLUE)
    arc(f,B,18,0,b,BLUE)
    f.label(A[0]+27,A[1]+7,'θA',16,9,True,BLUE)
    f.label(B[0]+17,B[1]-20,'θB',16,9,True,BLUE)
    f.line([c,project(c,a,48)],GRAY,.5,'dash')
    arc(f,c,23,a,b,BLUE)
    f.label(*project(c,radians(72),33),'Δθ',20,9,True,BLUE)
    dimension(f,A,c,a-pi/2,27,'d',14)
    dimension(f,c,B,b-pi/2,43,'d',14)
    dimension(f,A,pts[1],a+pi/2,15,'q',14)
    for i,(pt,off) in enumerate(zip(pts,[(-15,20),(8,7),(6,10),(10,-1),(10,0),(-29,-7)])):
        f.dot(*pt,1.65,INK,INK if i in (0,5) else WHITE)
        txt=['A = P₀','P₁','P₂','P₃','P₄','B = P₅'][i]
        f.label(pt[0]+off[0],pt[1]+off[1],txt,32 if i in (0,5) else 14,8.5,True)
    f.dot(*c,1.2)
    f.label(163,136,'C',12,9,True)
    f.line([(59,95),(82,95),bezier(pts,.61)],GRAY,.45)
    f.label(47,95,'r(t)',22,9,True)
    return f


def robot():
    f=Drawing(3,227,'Tư thế và vận tốc của robot vi sai trong hệ tọa độ bản đồ')
    frames(f,21,207,221,9)
    o=(123,112)
    theta=radians(31)
    def xy(x,y):
        return project(project(o,theta,x),theta+pi/2,y)
    def rect(cx,cy,u,v,face):
        coords=[xy(cx+sx*u,cy+sy*v) for sx,sy in [(-1,1),(1,1),(1,-1),(-1,-1)]]
        f.line(coords,INK,.75,face=face,name='Thân xe' if face==WHITE else 'Bánh xe')
    f.line([(21,o[1]),o,(o[0],207)],GRAY,.45,'dash')
    f.label(11,o[1],'yR',15,9,True)
    f.label(o[0],216,'xR',15,9,True)
    rect(0,0,55,42.5,WHITE)
    f.line([xy(-55,0),xy(55,0)],LIGHT,.5,'dash')
    f.line([xy(0,-40),xy(0,40)],GRAY,.45,'dash')
    for sign in [1,-1]:
        yy=sign*31.85
        rect(0,yy,10,4.5,'646B72')
        f.arrow(xy(10,yy),xy(36 if sign==1 else 44,yy),BLUE,1,scale=4)
        f.label(*xy(29,yy-8*sign),'vL' if sign==1 else 'vR',18,9,True,BLUE)
    f.arrow(o,xy(83,0),INK,.9,scale=5)
    f.label(*xy(89,0),'v',14,10,True)
    f.line([o,project(o,0,71)],GRAY,.5,'dash')
    arc(f,o,29,0,theta)
    f.label(*project(o,theta/2,40),'θ',14,9,True)
    f.dot(*o,1.6)
    f.label(*xy(-8,-6),'OR',14,8.5,True)
    arc(f,o,16,theta+.12,theta+1.35,BLUE)
    f.label(*xy(9,21),'ω',16,9,True,BLUE)
    dimension(f,xy(-55,42.5),xy(55,42.5),theta+pi/2,14,'0,44 m',34)
    dimension(f,xy(-55,-42.5),xy(-55,42.5),theta+pi,13,'0,34 m',32)
    f.arrow(xy(-26,-31.85),xy(-26,31.85),lw=.5,both=True)
    for yy in [-31.85,31.85]:
        f.line([xy(-31,yy),xy(-10,yy)],GRAY,.45)
    f.label(*xy(-33,8),'b',13,9,True)
    f.label(183,181,'b = 0,2548 m',70,8.5,True)
    return f


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as fp:
        return list(csv.DictReader(fp))


def inputs():
    matrix = WAREHOUSE/'all_125_trials.csv'
    records = rows(matrix)
    hashes = {r['path']:r['sha256'] for r in json.loads((WAREHOUSE/'audit_manifest.json').read_text())['files']}
    allrows, paths = {}, {}
    sources = [SRC,V12,Path(__file__).resolve(),Path(prev.__file__).resolve(),matrix,WAREHOUSE/'audit_manifest.json',
               MAP,MAP.with_suffix('.yaml'),BASE/'verification.json']
    for r in records:
        key = r['route_id'],r['planner'],r['method']
        allrows[key]=r
        if r['planner']=='ThetaStar':
            path = ROOT/r['source']
            assert digest(path)==hashes[r['source']]
            sources.append(path)
            data=json.loads(path.read_text())
            assert data['state_trace_fields']==['time_s','x_m','y_m','yaw_rad','linear_mps','angular_radps']
            paths[key[0],key[2]]=data
    assert len(allrows)==125 and len(paths)==25
    for route in ROUTES:
        for key in ('start','goal'):
            assert len({tuple(paths[route,m][key]) for m in METHODS})==1
        for planner in PLANNERS:
            assert len({allrows[route,planner,m]['raw_path_sha256'] for m in METHODS})==1
    assert {k for k,r in allrows.items() if r['success']=='False'}=={
        ('R03','SmacHybrid','pstmo'),('R04','ThetaStar','raw')}
    old=json.loads((BASE/'verification.json').read_text())
    for path in (BLOCKS, BLOCKS.parent/'trial_metrics.csv', BLOCKS.parent/'aggregate.json',
                 BLOCKS.parent.parent/'study_manifest.json'):
        assert digest(path)==old['inputs'][str(path.relative_to(ROOT))]
        sources.append(path)
    return allrows,paths,sources


def overview(paths):
    raw={rt: paths[rt,'raw'] for rt in ROUTES}
    f=prev.routes(raw)
    f.number=4
    f.drawing.find('.//wp:docPr',NS).attrib.update({'id':'4','name':'Hình 4'})
    for i,el in enumerate(f.group.findall('wps:wsp/wps:cNvPr',NS),1):
        el.set('id',str(4000+i))
    for top, group in [(9,('R01','R04')),(151,('R02','R03','R05'))]:
        for rt,col in zip(group,[BLUE,RED,INK]):
            points=raw[rt]['selected_path_xy']
            j=int(len(points)*.32)
            a,b=[(121+15*x,top+60-15*y) for x,y in (points[j-2],points[j+2])]
            f.arrow(a,b,col,.9,scale=4.6)
    return f


def legend(f, y, bars=False):
    for k,x in enumerate([2,41,86,120,184]):
        if bars:
            f.shape(LABELS[k],x,y-3,8,6,face=COLORS[k])
        else:
            f.line([(x,y),(x+13,y)],COLORS[k],1.05,DASHES[k])
        f.label(x+(11 if bars else 15),y,LABELS[k],46 if k==3 else 34,7.5,align='left')


def clip(points, box):
    """Liang-Barsky clipping, keeping separate visible fragments of a polyline."""
    x0,x1,y0,y1=box
    out=[]
    for (x,y),(a,b) in zip(points,points[1:]):
        lo,hi=0.,1.
        dx,dy=a-x,b-y
        for p,q in ((-dx,x-x0),(dx,x1-x),(-dy,y-y0),(dy,y1-y)):
            if p==0 and q<0:
                hi=-1
            elif p<0:
                lo=max(lo,q/p)
            elif p>0:
                hi=min(hi,q/p)
        if lo<hi:
            start=(x+lo*dx,y+lo*dy)
            if not out or hypot(out[-1][-1][0]-start[0],out[-1][-1][1]-start[1])>1e-7:
                out.append([start])
            out[-1].append((x+hi*dx,y+hi*dy))
    return out


def map_frame(f,box,top,scale,step):
    x0,x1,y0,y1=box
    left=120-scale*(x1-x0)/2
    right=240-left
    base=top+scale*(y1-y0)
    def xy(x,y):
        return left+(x-x0)*scale,base-(y-y0)*scale
    f.shape('Khung bản đồ',left,top,right-left,base-top,color=GRAY,lw=.55)
    if x0==-6:
        f.shape('Tường',left,top,right-left,base-top,face=GRAY)
        f.shape('Sàn',left+.1*scale,top+.1*scale,11.8*scale,7.8*scale,face=WHITE)
    for shelf in (-3,-1,1,3):
        for height in (3.5,-1.3):
            l,r=max(x0,shelf-.3),min(x1,shelf+.3)
            t,b=min(y1,height),max(y0,height-2.2)
            if r>l and t>b:
                f.shape('Kệ',*xy(l,t),scale*(r-l),scale*(t-b),face='C6C9CC')
    for v in np.arange(ceil(x0/step)*step,x1+.0001,step):
        xx,_=xy(v,y0)
        f.line([(xx,base),(xx,base+2)],lw=.5)
        f.label(xx,base+8,tick(v),18,7.5)
    for v in np.arange(ceil(y0/step)*step,y1+.0001,step):
        _,yy=xy(x0,v)
        f.line([(left-2,yy),(left,yy)],lw=.5)
        f.label(left-4,yy,tick(v),17,7.5,align='right')
    f.label(left-17 if x0==-6 else left+1,top-8,'y (m)',26,8,True)
    f.label(right+15,base+8,'x (m)',20,8,True)
    return xy


def path_chart(i,rt,paths):
    f=Drawing(5+2*i,306,rt+' — đường tham chiếu của năm phương án với Theta*')
    data=[paths[rt,m] for m in METHODS]
    arrays=[np.array(r['selected_path_xy']) for r in data]
    raw,p=arrays[0],arrays[-1]
    dist=np.min(np.sum((p[:,None,:]-raw[None,:,:])**2,axis=2),axis=1)
    cx,cy=p[int(np.argmax(dist))]
    window=cx-1.15,cx+1.15,cy-.72,cy+.72
    legend(f,7)
    loc=map_frame(f,(-6,6,-4,4),36,14,2)
    zoom=map_frame(f,window,174,80,.5)
    for j,arr in enumerate(arrays):
        color=COLORS[j]
        f.line([loc(x,y) for x,y in arr],color,.75,DASHES[j],name=LABELS[j])
        for seg in clip(arr,window):
            f.line([zoom(x,y) for x,y in seg],color,1.1 if j==4 else .85,DASHES[j],name=LABELS[j]+' — chi tiết')
    j=int(np.argmax(dist))
    f.arrow(zoom(*p[j-1]),zoom(*p[j+1]),COLORS[-1],1.05,scale=5.5)
    f.shape('Cửa sổ phóng to',*loc(window[0],window[3]),32.2,20.16,color=INK,lw=.55)
    f.label(72,24,'(a) '+rt+', Theta*',82,8.5,True)
    f.label(120,166,'(b) Chi tiết đường tham chiếu',106,8.5,True)
    angles=[]
    for name,key in [('A','start'),('B','goal')]:
        x,y,theta=data[-1][key]
        pos=loc(x,y)
        angles.append(f'{degrees(theta):.1f}°'.replace('.',',').replace('-','−'))
        if name=='A':
            f.arrow(project(pos,theta,-11.7),project(pos,theta,-2.4),INK,.9,scale=4.5)
        else:
            f.arrow(pos,project(pos,theta,11),INK,.9,scale=4.5)
        f.dot(*pos,1.8,INK,INK if name=='A' else WHITE)
        dx=-6 if x>3 or name=='A' else 6
        f.label(pos[0]+dx,pos[1]+(7 if rt=='R05' and name=='A' else 0),name,9,8.5,True)
    for j,angle in enumerate(angles):
        f.label(116+56*j,24,'θA' if j==0 else 'θB',14,8.5,True)
        f.label(123+56*j,24,'= '+angle,46,8,align='left')
    return f


def metrics(i,rt,records):
    f=Drawing(6+2*i,203,rt+' — thời gian và sai số bám theo bộ lập kế hoạch')
    legend(f,7,True)
    for key,factor,base,unit,interval in [(T,1,96,'(a) Thời gian thực thi (s)',10),
                                          (E,1000,184,'(b) RMSE (mm)',10)]:
        vals=[float(records[rt,p,m][key])*factor for p in PLANNERS for m in METHODS]
        ymax=ceil((max(vals)*1.09)/interval)*interval
        scale=65/ymax
        f.label(120,base-75,unit,130,8.5,True)
        for tickval in range(0,ymax+1,20 if ymax>=60 else 10):
            y=base-scale*tickval
            f.line([(23,y),(231,y)],LIGHT if tickval else INK,.45)
            f.label(15,y,str(tickval),14,7.5)
        f.line([(23,base-65),(23,base)],lw=.5)
        for j,planner in enumerate(PLANNERS):
            mid=44+j*41.5
            for k,method in enumerate(METHODS):
                x=mid+6.7*(k-2)
                h=vals[5*j+k]*scale
                failed=records[rt,planner,method]['success']=='False'
                f.shape(planner+' / '+method,x-2.9,base-h,5.8,h,face=WHITE if failed else COLORS[k],
                        color=COLORS[k] if failed else None)
                if failed:
                    for yy in np.arange(base-1,base-h+5,-5):
                        f.line([(x-2.9,yy),(x+2.9,yy-4)],COLORS[k],.5)
                    f.shape('Nền dấu',x-3.5,base-h-9,7,7,face=WHITE)
                    f.label(x,base-h-5,'×',10,9)
            if key==E:
                f.label(mid,base+10,SHORT[j],40,7.5)
    return f


def grid(f,top,height,ticks,title,left=29,right=231):
    def y(v):
        return top+height*(ticks[-1]-v)/(ticks[-1]-ticks[0])
    if title: f.label(122,top-11,title,212,8.5,True)
    for v in ticks:
        f.line([(left,y(v)),(right,y(v))],LIGHT if v else GRAY,.45 if v else .65)
        f.label(left-4,y(v),tick(v),23,7.5,align='right')
    f.line([(left,top),(left,top+height)],lw=.5)
    return y


def differences(records):
    f=Drawing(15,332,'Chênh lệch giữa PSTMO và từng đối chứng trong khảo sát')
    for i,(key,factor,ticks,title) in enumerate([
            (T,1,[-9,-6,-3,0,3],'(a) Thời gian thực thi (s)'),
            (E,1000,[-20,-15,-10,-5,0,5,10],'(b) RMSE (mm)'),
            (K,1,[-600,-400,-200,0,100],'(c) Tích phân bình phương độ cong tham chiếu (m⁻¹)')]):
        top=34+i*106
        y=grid(f,top,67,ticks,'')
        f.label(118,top-25,title,234,8.5,True)
        for j,method in enumerate(METHODS[:-1]):
            x=54+j*50
            vals=[]
            for rt in ROUTES:
                for pl in PLANNERS:
                    a,b=[records[rt,pl,m] for m in ('pstmo',method)]
                    if key==K or a['success']==b['success']=='True':
                        vals.append((float(a[key])-float(b[key]))*factor)
            n=sum(v < -1e-12 for v in vals)
            f.label(x,top-10,f'{n}/{len(vals)}',35,8)
            lo,hi=y(min(vals)),y(max(vals))
            f.line([(x,lo),(x,hi)],lw=.75)
            for yy in (lo,hi):
                f.line([(x-5,yy),(x+5,yy)],lw=.65)
            f.dot(x,y(fmean(vals)),2.15,BLUE,BLUE)
            if i==2:
                f.label(x,top+77,LABELS[j],50,8)
    return f


def signals(paths):
    f=Drawing(16,370,'Đường tham chiếu, quỹ đạo thực thi và vận tốc góc trên R02 với Theta*')
    f.line([(13,7),(37,7)],INK,.9,'dash')
    f.label(72,7,'Tham chiếu',61,8)
    f.line([(122,7),(146,7)],RED,1)
    f.label(177,7,'Thực thi',52,8)
    f.label(56,23,'(a)   y (m)',90,8.5,True)
    f.label(181,23,'(b)   ω (rad/s)',96,8.5,True)
    box=.7,2.8,.4,1.4
    for i,m in enumerate(METHODS):
        record=paths['R02',m]
        trace=np.array(record['ground_truth_state_trace'])
        base=86+i*64
        def xy(x,y):
            return 19+43*(x-.7),base-43*(y-.4)
        def pos(t,omega):
            return 137+1.56*t,base-21.5-78*omega
        f.label(118,base-53,LABELS[i],82,8.5,True)
        f.shape('Vùng rẽ',19,base-43,90.3,43,color=GRAY,lw=.45)
        for left,right in ((.7,1.3),(2.7,2.8)):
            f.shape('Kệ',*xy(left,1.4),43*(right-left),4.3,face='C6C9CC')
        for v in [.5,1]:
            x,y=xy(.7,v)
            f.line([(x-2,y),(x,y)],lw=.4)
            f.label(9,y,tick(v),16,7.5)
        for v in (1,1.5,2,2.5):
            x,y=xy(v,.4)
            f.line([(x,y),(x,y+2)],lw=.4)
            if i==4:
                f.label(x,y+9,tick(v),16,7.5)
        for v in (-.25,0,.25):
            f.line([pos(0,v),pos(60,v)],LIGHT if v else GRAY,.45)
            f.label(123,pos(0,v)[1],tick(v),24,7.5)
        for v in range(0,61,10):
            x=pos(v,0)[0]
            f.line([(x,base-41),(x,base-2)],LIGHT,.35)
            if i==4 and v%20==0:
                f.label(x,base+9,str(v),15,7.5)
        pts=trace[:,1:3]
        for a,dash in [(record['selected_path_xy'],'dash'),(pts,None)]:
            for seg in clip(a,box):
                f.line([xy(x,y) for x,y in seg],INK if dash else RED,.8 if dash else .95,dash,name=LABELS[i])
        j=int(np.argmin(abs(pts[:,0]-1.95)))
        f.arrow(xy(*pts[j-2]),xy(*pts[j+2]),RED,1,scale=4.5)
        assert max(trace[:,0])<60 and max(abs(trace[:,5]))<=.25
        f.line([pos(t,w) for t,w in trace[:,[0,5]]],BLUE,.65,name='ω — '+LABELS[i])
    f.label(64,363,'x (m)',35,8,True)
    f.label(184,363,'t (s)',35,8,True)
    return f


def blocks(records):
    f=Drawing(17,327,'Chênh lệch theo tuyến và bộ lập kế hoạch của các lần lặp cùng đạt')
    pairs={(r['scenario'],r['planner'],r['metric']):float(r['pstmo_minus_constrained']) for r in rows(BLOCKS)}
    for k,(metric,scale,ticks,title) in enumerate([
            (T,1,[-8,-6,-4,-2,0,2],'(a) Thời gian thực thi (s)'),
            (E,1000,[-15,-10,-5,0,5],'(b) RMSE (mm)'),
            ('executed_curvature_energy_1pm',1,[-3,-2,-1,0,1],
             '(c) Tích phân bình phương độ cong thực thi (m⁻¹)')]):
        top=21+104*k
        y=grid(f,top,78,ticks,title,left=26)
        vals=[pairs[records[rt,pl,'raw']['route'],pl,metric]*scale for rt in ROUTES for pl in PLANNERS]
        assert sum(v<0 for v in vals)==[24,19,24][k] and ticks[0]<min(vals)<=max(vals)<ticks[-1]
        mean=y(fmean(vals))
        f.line([(26,mean),(231,mean)],RED,.7,'dash')
        for i,rt in enumerate(ROUTES):
            x=26+41*i
            if i:
                f.line([(x,top),(x,top+78)],GRAY,.45,'dot')
            if k==2:
                f.label(x+20.5,319,rt,32,8)
        for i,v in enumerate(vals):
            f.dot(26+8.2*(i+.5),y(v),1.75,BLUE,BLUE)
    return f


def errors():
    trials=rows(BLOCKS.parent/'trial_metrics.csv')
    f=Drawing(18,223,'Sai số vị trí cuối theo phương án trong 250 lượt kiểm chứng lặp')
    f.label(105,8,'Sai số vị trí cuối (m)',150,8.5,True)
    def y(v):
        return 197-75*log10(v/.015)
    for v in [.02,.05,.10,.2,.5,1,2,4]:
        f.label(14,y(v),tick(v),26,8)
        f.line([(30,y(v)),(232,y(v))],RED if v==.1 else LIGHT,.8 if v==.1 else .4,'dash' if v==.1 else None)
    f.line([(30,15),(30,197),(232,197)],lw=.6)
    f.label(190,9,'×  Không đạt',76,8,color=RED)
    for i,m in enumerate(METHODS[-2:]):
        mid=80+101*i
        f.label(mid,210,LABELS[i+3],68,8.5)
        vals=sorted((float(r['final_position_error_m']),r['success']=='True') for r in trials if r['method']==m)
        assert len(vals)==125
        placed=[]
        for v,ok in vals:
            yy=y(v)
            xx=next(mid+z for j in range(16) for z in (2.85*j,-2.85*j)
                    if all(hypot(mid+z-a,yy-b)>(2.72 if ok and passed else 4.5) for a,b,passed in placed))
            placed.append((xx,yy,ok))
            if ok:
                f.dot(xx,yy,.94,BLUE,BLUE)
            else:
                for sign in [-1,1]:
                    f.line([(xx-1.6,yy-sign*1.6),(xx+1.6,yy+sign*1.6)],RED,.95)
    return f


def figures():
    records,paths,sources=inputs()
    figs=[pipeline(),curve(),robot(),overview(paths)]
    for i,rt in enumerate(ROUTES):
        figs.extend([path_chart(i,rt,paths),metrics(i,rt,records)])
    figs.extend([differences(records),signals(paths),blocks(records),errors()])
    assert [fig.number for fig in figs]==list(range(1,19))
    return figs,sources


CAPTIONS=[
    'Từ đường gốc đến quỹ đạo thực thi trong Nav2. Khung nét đứt giới hạn các bước của PSTMO. RPP nhận đường tham chiếu và tính lệnh vận tốc.',
    'Chuyển tiếp Bézier bậc năm tại góc rẽ trái Δθ = 90°, với q = 0,30d. Mũi tên trên đường cong chỉ chiều tăng của t từ A đến B. Các đường gióng cho biết tọa độ của A và B trong hệ trục bản đồ.',
    'Robot vi sai nhìn từ trên xuống. Vận tốc hai bánh vL và vR tạo vận tốc tiến v và vận tốc góc ω. Chiều quay dương ngược chiều kim đồng hồ. Kích thước ghi trên hình là của hình bao dùng để kiểm tra đường.',
    'Năm đường gốc do Theta* lập trên cùng bản đồ kho. Chấm đặc chỉ điểm đầu, ô vuông rỗng chỉ đích và mũi tên chỉ chiều đi. Các tuyến chung điểm đầu hoặc đích được tách sang hai ô.',
    'R01 đi từ lối phía tây nam sang lối phía đông bắc. Khung chữ nhật ở (a) khoanh vùng vào lối thứ hai, được phóng to ở (b). Mũi tên đen chỉ hướng đặt trước, mũi tên trên đường PSTMO chỉ chiều đi.',
    'Thời gian và sai số bám đường trên R01. Mỗi cụm cột ứng với một bộ lập kế hoạch, mỗi cột là kết quả một lượt. Cả 25 lượt đều đạt.',
    'R02 đi chéo qua kho. Năm đường tham chiếu gần trùng nhau ở tỷ lệ toàn tuyến (a). Ô (b) cho thấy cách mỗi đường đổi hướng khi đi sang phải qua hành lang ngang.',
    'Thời gian và RMSE trên R02, một lượt cho mỗi tổ hợp. Hai hàng dùng cùng thứ tự bộ lập kế hoạch để đối chiếu tốc độ hoàn thành với độ chính xác bám đường.',
    'R03 đổi lối theo hình chữ U. Hướng đầu và hướng đích ngược nhau trên trục y. Ô (b) phóng to đoạn rời lối xuất phát.',
    'Thời gian và RMSE trên R03. Cột gạch chéo có dấu × là lượt PSTMO với Smac Hybrid vượt ngưỡng sai số vị trí cuối.',
    'R04 đi từ phía tây bắc xuống phía đông nam. Ô (b) phóng to đoạn đổi hướng đầu tiên khi robot rời lối dọc bên trái.',
    'Thời gian và RMSE trên R04. Cột gạch chéo có dấu × là lượt đường gốc với Theta* không đạt điều kiện vị trí cuối. Bốn lượt hậu xử lý cùng đầu vào đều đạt.',
    'R05 bắt đầu theo chiều dương của trục x và kết thúc theo chiều dương của trục y. Ô (b) cho thấy đoạn tiếp cận lối rẽ trên hành lang ngang.',
    'Thời gian và RMSE trên R05 trong ma trận khảo sát. Cả 25 lượt đều đạt. Các lượt không đạt khi lặp lại nhiệm vụ được phân tích riêng ở Mục III-I.',
    'Chênh lệch bằng PSTMO trừ từng đối chứng. Chấm biểu diễn trung bình, hai đầu đoạn thẳng là cực trị. Phân số ghi số cặp giảm trên tổng số cặp. Hai hàng đầu dùng các cặp cùng đạt, hàng cuối dùng đủ 25 cặp đường.',
    'R02 với Theta*. Mỗi hàng ghép đường tham chiếu và quỹ đạo thực thi trong vùng rẽ (a) với vận tốc góc chưa lọc trên toàn tuyến (b). Thời gian tính từ đầu từng lượt.',
    'Chênh lệch trung bình giữa PSTMO và Constrained trên các cặp cùng đạt. Trong mỗi tuyến, từ trái qua phải là A*, Dijkstra, Theta*, Smac 2D và Smac Hybrid. Đường đứt là trung bình đều của 25 nhóm.',
    'Sai số vị trí cuối của 250 lượt lặp trên thang logarit. Mỗi ký hiệu là một lượt, dàn ngang để tách các giá trị gần nhau. Đường đứt đánh dấu ngưỡng 0,10 m. Dấu × chỉ lượt không đạt.',
]


def revise(tree,charts):
    paragraphs=tree.find(tag('w:body')).findall(tag('w:p'))
    original=[i for i,p in enumerate(paragraphs) if p.find('.//w:drawing',NS) is not None]
    assert len(original)==20
    def replace(i,value):
        texts=paragraphs[i].findall('./w:r/w:t',NS)
        assert len(texts)==1,i
        texts[0].text=value
    def edit(i,a,b):
        s=body_text(paragraphs[i])
        assert a in s
        replace(i,s.replace(a,b))

    # Repair references to the two illustrations specific to ver13 first.
    replace(8,'Hai góc đầu của tuyến R01 cho thấy giới hạn này. Trong lần lặp thứ nhất với Theta*, cạnh chung dài 0,860 m. Nếu mỗi góc dùng phần cắt ưu tiên 0,800 m, hai chuyển tiếp chồng lấn 0,740 m. PSTMO rút phần cắt xuống 0,405 m ở mỗi góc. Nhờ đó, robot có thể đi qua cả hai góc bằng hai đường cong nối với nhau bởi một đoạn thẳng dài 0,050 m.')
    edit(16,'Trong tình huống ở Hình 1','Trong ví dụ R01')
    edit(69,'Trở lại Hình 1','Ở hai góc đầu của R01')
    edit(132,'Hình 1 lấy ví dụ từ bộ lặp trên tuyến này.', 'Ví dụ mở đầu bài báo lấy từ bộ lặp trên tuyến này.')
    edit(295,'như ở Hình 1','như trong ví dụ R01 ở Mục I')
    edit(315,'Trong Hình 19, mỗi điểm biểu diễn một đầu vào. Có 18/25 nhóm cùng giảm thời gian và RMSE.', 'Đối chiếu hai hàng đầu của Hình 18 theo từng vị trí cho thấy có 18/25 nhóm cùng giảm thời gian và RMSE.')
    replace(335,'Khi chọn phương án cho một tuyến giao nhận, trước hết cần kiểm tra khoảng hở của thân xe khi di chuyển và sai số dừng tại điểm giao hàng. Với các phương án đạt hai yêu cầu này, có thể so sánh thời gian và RMSE theo từng bộ lập kế hoạch như ở Mục III-H. Ví dụ R01 cho thấy cùng một thay đổi ở tầng hậu xử lý có thể làm tăng hoặc giảm khoảng hở tùy đường đầu vào.')
    for i,p in enumerate(paragraphs):
        if i in original or i-1 in original:
            continue
        for node in p.findall('./w:r/w:t',NS):
            def renumber(match):
                n=int(match[1])
                assert n not in (1,19)
                return 'Hình '+str(18 if n==20 else n-1)
            node.text=re.sub(r'Hình (\d+)',renumber,node.text or '')
    k=0
    for j,i in enumerate(original,1):
        assert body_text(paragraphs[i+1]).startswith(f'Hình {j}.')
        if j in (1,19):
            for p in paragraphs[i:i+2]:
                p.getparent().remove(p)
            continue
        drawing=paragraphs[i].find('.//w:drawing',NS)
        drawing.getparent().replace(drawing,charts[k].drawing)
        replace(i+1,f'Hình {k+1}. '+CAPTIONS[k])
        k+=1
    replace(35,'Gọi Q = {q₀, …, qₙ} là đường đầu vào. Tại mỗi đỉnh C, các vectơ đơn vị u và w lần lượt chỉ hướng đi vào và đi ra. PSTMO trước hết kiểm tra từng thao tác theo hình bao và giới hạn chuyển động. Sau đó, thuật toán kiểm tra xem hai thao tác kế tiếp có thể cùng sử dụng cạnh nối hai đỉnh hay không. Hình 1 chỉ ra vị trí của hai bước này trước khi RPP nhận đường tham chiếu.')
    replace(41,'Trên Hình 2, hai tiếp tuyến tại A và B hợp với chiều dương của trục x các góc θA và θB. Góc chuyển hướng Δθ được đo từ u đến w. Đặt A = C − du và B = C + dw, trong đó d > 0 là chiều dài cắt trên mỗi cạnh. Với q = αd và 0 < α ≤ 0,5, công thức (1) xác định sáu điểm điều khiển. Tham số t trong (2) xác định vị trí trên đường cong và không biểu thị thời gian.')
    replace(84,'Trong Hình 3, OR là trung điểm trục bánh và θ là góc từ trục x của bản đồ đến hướng tiến của robot. Khi bánh phải chạy nhanh hơn bánh trái, thân xe quay theo chiều dương. Để kiểm tra động học, PSTMO dùng khoảng cách bánh b = 0,2548 m. Mô hình dẫn động trong mô phỏng dùng giá trị hiệu dụng 0,2834 m (Bảng I). Sự khác biệt này cần được tính đến khi đối chiếu giới hạn vận tốc bánh với chuyển động thực thi.')
    replace(94,'Hình 4 đặt năm tuyến lên bản đồ chiếm chỗ có độ phân giải 0,05 m/ô. R01 và R03 cùng xuất phát nhưng kết thúc ở hai phía khác nhau của hành lang ngang. R03 và R04 cùng đích nhưng tiếp cận từ hai lối khác nhau. Bảng III ghi tọa độ hai đầu mỗi tuyến.')
    replace(133,'Hình 5 so sánh năm phương án trên cùng đường gốc của Theta*. A và B là điểm đầu và đích, với góc hướng tương ứng θA và θB. Góc hướng đo từ chiều dương của trục x, lấy chiều ngược kim đồng hồ làm chiều dương. Tâm vùng phóng to là mẫu PSTMO có khoảng cách lớn nhất đến đỉnh đường gốc gần nhất. Các Hình 7, 9, 11 và 13 dùng cùng quy tắc và giữ tỷ lệ hai trục bằng nhau trong từng ô.')
    replace(141,'Tích phân bình phương độ cong của đường tham chiếu giảm từ 146,25 m⁻¹ với đường gốc và 18,62 m⁻¹ với Constrained xuống 2,38 m⁻¹ với PSTMO. Thời gian thực thi giảm ít hơn nhiều về tỷ lệ. Hình 6 cho phép kiểm tra trên từng đầu vào liệu robot đến sớm hơn có đồng thời bám đường sát hơn hay không.')
    replace(157,'Trên R02, phần lớn khác biệt hình học tập trung ở các đoạn rẽ. Hình 7 phóng to một đoạn như vậy. Để biết thay đổi cục bộ này đi kèm kết quả nào trên cả hành trình, chúng tôi đối chiếu thời gian và RMSE của từng bộ lập kế hoạch trong Bảng VII và Hình 8.')
    replace(183,'Ở R03, robot phải đổi hướng tổng cộng nửa vòng để trở về phía nam của kho (Hình 9). Đường chữ U đặt ra hai yêu cầu riêng. Các chuyển tiếp phải ghép được trên những cạnh ngắn giữa hai góc và robot phải dừng đúng tư thế khi đến lối đích.')
    replace(189,'Với Smac Hybrid, lượt PSTMO kết thúc điều hướng ở vị trí cách đích 0,102385 m. Mức vượt ngưỡng chỉ 2,385 mm nhưng đủ để xếp lượt này vào nhóm không đạt. Hình 10 đánh dấu cả hai giá trị đo của lượt đó để tránh diễn giải thời gian ngắn như một lần hoàn thành sớm.')
    replace(205,'Trên R04, đường đi đổi hướng ngay sau khi rời điểm xuất phát (Hình 11). Bảng XI và Hình 12 đối chiếu kết quả thực thi của năm bộ lập kế hoạch. Riêng với Theta*, cần xét trạng thái hoàn thành trước khi so sánh thời gian.')
    replace(229,'Khác với bốn tuyến trước, R05 bắt đầu ngay trong hành lang ngang (Hình 13). Bảng XIII và Hình 14 ghi nhận đủ 25 lượt đạt trong khảo sát. Kết quả lặp ở Mục III-H cho thấy vì sao một lượt trên mỗi đầu vào chưa đủ để đánh giá khả năng hoàn thành nhiệm vụ.')
    replace(278,'Hình 16 đặt hai câu hỏi cho cùng năm lượt chạy trên R02 với Theta*. Robot bám đường tham chiếu như thế nào tại đoạn rẽ, và vận tốc góc thay đổi ra sao trong suốt hành trình? Dữ liệu vị trí và vận tốc góc đều lấy từ trạng thái robot do Gazebo ghi lại.')
    replace(281,'Cả năm lượt đều đạt vận tốc góc dương gần 0,25 rad/s, nhưng thời điểm bắt đầu và kết thúc mỗi lần rẽ khác nhau. PSTMO hoàn thành trong 55,764 s, sớm hơn Constrained 0,939 s và muộn hơn Simple 0,636 s. Vì RPP tính lệnh vận tốc từ đường tham chiếu, riêng biên độ vận tốc góc ở một đoạn rẽ chưa đủ để giải thích chênh lệch thời gian toàn tuyến.')
    replace(330,'Trong Hình 18, một số lượt R05 kết thúc khi robot còn cách đích vài mét. Thời gian đo trên các cặp cùng đạt bỏ qua chi phí phục hồi và chạy lại những lượt như vậy. Do chưa đo thời gian phục hồi theo một quy trình chung, mức tiết kiệm 2,857 s chưa thể quy đổi thành mức tăng năng suất vận chuyển.')
    # Use typographic subscripts in narrative text, matching the drawings.
    for i,pattern in [(41,r'θ[AB]'),(83,r'v[LR]'),(84,r'OR'),(133,r'θ[AB]')]:
        node=paragraphs[i].find('w:r',NS)
        s=node.find('w:t',NS).text
        for token in re.split('('+pattern+')',s):
            sub=bool(re.fullmatch(pattern,token))
            for j,part in enumerate(list(token) if sub else [token]):
                new=deepcopy(node)
                t=new.find('w:t',NS)
                t.text=part
                t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
                if j:
                    prev.word(new.find('w:rPr',NS),'vertAlign','subscript')
                node.addprevious(new)
        node.getparent().remove(node)


def package(charts):
    out = BytesIO()
    with ZipFile(SRC) as src, ZipFile(out, 'w') as dst:
        for info in src.infolist():
            path = info.filename
            if path.startswith('word/media/'):
                continue
            data = src.read(path)
            if path == 'word/document.xml':
                tree = ET.fromstring(data)
                revise(tree,charts)
                data = xml(tree)
            elif path == 'word/_rels/document.xml.rels':
                rels = ET.fromstring(data)
                for rel in list(rels):
                    if rel.get('Type').endswith('/image'):
                        rels.remove(rel)
                data = xml(rels)
            elif path == 'docProps/core.xml':
                props = ET.fromstring(data)
                for elem in props:
                    key = ET.QName(elem).localname
                    if key == 'subject':
                        elem.text = 'PSTMO Journal ver15'
                    if key == 'revision':
                        elem.text = '15'
                data = xml(props)
            dst.writestr(info,data)
    return out.getvalue()


def verify(data):
    with ZipFile(SRC) as old, ZipFile(BytesIO(data)) as new:
        assert not new.testzip()
        assert not any(part.startswith('word/media/') for part in new.namelist())
        orig = ET.fromstring(old.read('word/document.xml'))
        final = ET.fromstring(new.read('word/document.xml'))
        with ZipFile(V12) as source:
            baseline=ET.fromstring(source.read('word/document.xml'))
        equations = final.xpath('//w:body/w:p[.//m:oMath]/w:r/w:t/text()',
                                namespaces={**NS,'m':'http://schemas.openxmlformats.org/officeDocument/2006/math'})
        assert re.findall(r'\((\d+)\)', ''.join(equations)) == list('123456789')
        for name,n in [('tbl',23),('tc',696),('oMath',12),('sectPr',2)]:
            def elements(doc):
                return [ET.tostring(x, method='c14n', exclusive=True) for x in
                        doc.xpath('//*[local-name()=$name]',name=name)]
            assert len(elements(orig))==n and elements(orig)==elements(final)==elements(baseline),name
        def paragraphs(tree):
            return [body_text(p) for p in tree.findall('w:body/w:p',NS)]
        before, after = paragraphs(orig), paragraphs(final)
        head = 'TÀI LIỆU THAM KHẢO'
        assert before[before.index(head):] == after[after.index(head):]
        assert paragraphs(baseline)[paragraphs(baseline).index(head):]==after[after.index(head):]
        assert len(after)-after.index(head)==55
        assert re.findall(r'\[\d+\]', ' '.join(before))==re.findall(r'\[\d+\]', ' '.join(after))
        assert [p for p in after if re.match(r'^Hình \d+\.',p)] == [
            f'Hình {i}. {text}' for i,text in enumerate(CAPTIONS,1)]
        mentions = re.findall(r'Hình (\d+)', ' '.join(after))
        assert set(mentions)==set(map(str,range(1,19))) and min(mentions.count(i) for i in mentions)>=2
        assert len(final.findall('.//wpg:wgp',NS))==18
        assert not final.findall('.//a:blip',NS)
        ids = final.xpath('//wps:cNvPr/@id', namespaces=NS)
        assert len(ids)==len(set(ids))
        return {'word_groups':18,'shapes':len(ids),'text_boxes':len(final.findall('.//wps:txbx',NS)),
                'tables':23,'numbered_equations':9,'references':54,'raster_images':0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    assert digest(SRC)=='4d6096d64993570bf9c368a15ea68f862229ab36cd904357c9133029ac8cb5ce'
    assert digest(V12)=='91b5ef3caeee63c9ac5cc5b27dd8d3ef1687a47fb19e8b83bd1ea9c6acc30b82'
    charts, sources = figures()
    data = package(charts)
    stats = verify(data)
    audit = dict(stats, word_sha256=prev.sha256(data).hexdigest(),
                 inputs={str(p.relative_to(ROOT)):digest(p) for p in sources})
    if args.check:
        assert DOC.read_bytes()==data and json.loads(AUDIT.read_text())==audit
    else:
        if DOC.exists() and (not AUDIT.exists() or digest(DOC)!=json.loads(AUDIT.read_text())['word_sha256']):
            raise SystemExit('Word file changed outside builder. Preserve manual edits first.')
        DOC.write_bytes(data)
        AUDIT.write_text(json.dumps(audit,indent=2)+'\n')
    print(stats)


if __name__ == '__main__':
    main()
