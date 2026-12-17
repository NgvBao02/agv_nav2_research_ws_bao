"""Build the compact, editable journal figures from ver13 and measured data."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from itertools import groupby
import json
from math import comb, hypot
from pathlib import Path
import re
from zipfile import ZipFile

from lxml import etree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'Viet_bao/journal/ver13'
OUT = BASE.parent / 'ver14'
SRC = BASE / 'PSTMO_JOURNAL_VER13_FULL_MANUSCRIPT.docx'
DEST = OUT / 'PSTMO_JOURNAL_VER14_FULL_MANUSCRIPT.docx'
AUDIT = OUT / 'verification.json'
WAREHOUSE = ROOT / 'docs/warehouse_cross_aisles_5_routes'
MAP = ROOT / 'src/vacuum_robot_gazebo/maps/warehouse_cross_aisles.pgm'
BLOCKS = ROOT / 'results/pstmo_journal_repeatability_20261011/analysis/block_differences.csv'
NS = dict(w='http://schemas.openxmlformats.org/wordprocessingml/2006/main',
          wp='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
          a='http://schemas.openxmlformats.org/drawingml/2006/main',
          wpg='http://schemas.microsoft.com/office/word/2010/wordprocessingGroup',
          wps='http://schemas.microsoft.com/office/word/2010/wordprocessingShape')
INK, GRAY, LIGHT = '151719', '575C60', 'CDD1D3'
BLUE, RED = '124D74', 'A54020'


def tag(name):
    ns, local = name.split(':')
    return '{%s}%s' % (NS[ns], local)


def add(parent, element, **attrs):
    return ET.SubElement(parent, tag(element), {
        tag(k) if ':' in k else k: str(v) for k, v in attrs.items()})


def word(parent, name, value):
    return add(parent, 'w:' + name, **{'w:val': value})


def emu(x):
    return round(12700 * x)


def fill(node, color):
    if color:
        add(add(node, 'a:solidFill'), 'a:srgbClr', val=color)
    else:
        add(node, 'a:noFill')


class Figure:
    """One inline Word drawing group. Geometry is specified in print points."""
    def __init__(self, number, height, title, width=236):
        self.number = number
        self.n = 0
        self.drawing = ET.Element(tag('w:drawing'), nsmap=NS)
        inline = add(self.drawing, 'wp:inline', distT=0, distB=0, distL=0, distR=0)
        extent = dict(cx=emu(width), cy=emu(height))
        add(inline, 'wp:extent', **extent)
        add(inline, 'wp:docPr', id=number, **{'name': f'Hình {number}', 'descr': title})
        data = add(add(inline, 'a:graphic'), 'a:graphicData', uri=NS['wpg'])
        self.group = add(data, 'wpg:wgp')
        add(self.group, 'wpg:cNvGrpSpPr')
        xfrm = add(add(self.group, 'wpg:grpSpPr'), 'a:xfrm')
        for prefix in ('off', 'ext', 'chOff', 'chExt'):
            add(xfrm, 'a:'+prefix, **(extent if prefix.lower().endswith('ext') else dict(x=0, y=0)))

    def shape(self, name, x, y, w, h, kind='rect', color=None, lw=.6,
              face=None, dash=None, text=False):
        self.n += 1
        sp = add(self.group, 'wps:wsp')
        add(sp, 'wps:cNvPr', id=1000*self.number+self.n, **{'name': name})
        add(sp, 'wps:cNvSpPr', txBox=int(text))
        pr = add(sp, 'wps:spPr')
        xf = add(pr, 'a:xfrm')
        add(xf, 'a:off', x=emu(x), y=emu(y))
        add(xf, 'a:ext', cx=emu(w), cy=emu(h))
        if isinstance(kind, str):
            add(add(pr, 'a:prstGeom', prst=kind), 'a:avLst')
        else:
            geom = add(pr, 'a:custGeom')
            for child in ('avLst', 'gdLst', 'ahLst', 'cxnLst'):
                add(geom, 'a:'+child)
            add(geom, 'a:rect', l='l', t='t', r='r', b='b')
            path = add(add(geom, 'a:pathLst'), 'a:path', w=emu(w), h=emu(h),
                       fill='norm' if face else 'none', stroke=int(bool(color)))
            for i, (px, py) in enumerate(kind):
                add(add(path, 'a:lnTo' if i else 'a:moveTo'), 'a:pt', x=emu(px-x), y=emu(py-y))
            if face:
                add(path, 'a:close')
        fill(pr, face)
        ln = add(pr, 'a:ln', w=emu(lw), cap='flat')
        fill(ln, color)
        if dash:
            add(ln, 'a:prstDash', val=dash)
        add(ln, 'a:round')
        if not text:
            add(sp, 'wps:bodyPr')
        return sp

    def line(self, pts, color=INK, lw=.6, dash=None, face=None, name='Nét vẽ'):
        xs, ys = zip(*pts)
        return self.shape(name, min(xs), min(ys), max(.01, max(xs)-min(xs)),
                          max(.01, max(ys)-min(ys)), pts, color, lw, face, dash)

    def dot(self, x, y, r=1.45, color=INK, face=INK, name='Điểm'):
        self.shape(name, x-r, y-r, 2*r, 2*r, 'ellipse', color, .6, face)

    def label(self, x, y, value, width, size=8, italic=False, color=INK, align='center'):
        height = size+4
        sp = self.shape(value, x-{'center': width/2, 'left': 0, 'right': width}[align],
                        y-height/2, width, height, text=True)
        p = add(add(add(sp,'wps:txbx'), 'w:txbxContent'), 'w:p')
        pp = add(p, 'w:pPr')
        word(pp, 'pStyle', 'Normal')
        add(pp, 'w:spacing', **{'w:before': 0, 'w:after': 0, 'w:line': int(size*24), 'w:lineRule': 'exact'})
        add(pp, 'w:ind', **{'w:firstLine': 0, 'w:left': 0, 'w:right': 0})
        word(pp, 'jc', align)
        r = add(p, 'w:r')
        rp = add(r, 'w:rPr')
        add(rp, 'w:rFonts', **{'w:'+k: 'Times New Roman' for k in ('ascii','hAnsi','cs','eastAsia')})
        word(rp, 'i', int(italic))
        word(rp, 'color', color)
        word(rp, 'sz', int(size*2))
        add(r, 'w:t').text = value
        add(add(sp, 'wps:bodyPr', lIns=0, rIns=0, tIns=0, bIns=0, wrap='none', anchor='ctr'), 'a:noAutofit')

    def arrow(self, start, end, color=INK, lw=.5, both=False, scale=3.5):
        self.line([start, end], color, lw)
        for (x,y),(a,b) in [(start,end),(end,start)][:2 if both else 1]:
            z = scale / hypot(a-x,b-y)
            u, v = (a-x)*z, (b-y)*z
            self.line([(a,b),(a-u+.34*v,b-v-.34*u),(a-u-.34*v,b-v+.34*u)],
                      None, face=color, name='Đầu mũi tên')


def bezier(controls, t):
    n = len(controls)-1
    weights = [comb(n, i)*(1-t)**(n-i)*t**i for i in range(n+1)]
    return tuple(sum(a*b for a, b in zip(coords, weights)) for coords in zip(*controls))


def shared(path):
    """Rotate the measured edge to horizontal, without changing angle or scale."""
    corners = json.loads(path.read_text())['events'][-1]['corner_search']
    a, b = corners[:2]
    length = a['outgoing_length']
    assert a['selected_control_fraction'] == b['selected_control_fraction'] == .32
    assert length == .860233 and a['selected_trim'] == b['selected_trim'] == .405116
    assert a['preferred_trim'] == b['preferred_trim'] == .8
    from math import cos, sin
    f = Figure(1, 157, 'Chiều dài cắt trên cạnh chung của hai góc liên tiếp')
    x, z, y = 55, 177, 109
    scale = (z-x)/length
    d = scale*a['selected_trim']
    p = scale*a['preferred_trim']
    f.label(12, 12, '(a)', 18, 9)
    f.label(12, 90, '(b)', 18, 9)
    for xx, lab in [(x,'C₁'),(z,'C₂')]:
        f.label(xx, 8, lab, 15, 9, True)
        f.line([(xx,15),(xx,57)],GRAY,.4)
        f.line([(xx,81),(xx,y)],GRAY,.4,'dash')
    f.label(116, 8, 'L = 0,860 m', 70, 8.5, True)
    f.arrow((x,18),(z,18),both=True)
    f.shape('Phần chồng lấn', z-p, 32, 2*p-z+x, 16, face='E4E6E8')
    for xx in (z-p,x+p):
        f.line([(xx,26),(xx,56)],GRAY,.45,'dash')
    f.arrow((x,32),(x+p,32),BLUE,1.1,scale=4)
    f.arrow((z,48),(z-p,48),RED,1.1,scale=4)
    f.label(109,25,'0,800 m',48,color=BLUE)
    f.label(122,55,'0,800 m',48,color=RED)
    f.label(116,40,'0,740 m',60,8.5)
    f.line([(z-p,63),(z-p,66),(x+p,66),(x+p,63)],INK,.45)
    f.label(116,72,'Phần chồng lấn',80)
    f.arrow((x,95),(x+d,95),BLUE,.55,both=True)
    f.arrow((z-d,95),(z,95),RED,.55,both=True)
    for xx,col in [(x+d/2,BLUE),(z-d/2,RED)]:
        f.label(xx,87,'0,405 m',47,8,color=col)
    for xx in (x+d,z-d):
        f.line([(xx,91),(xx,111)],GRAY,.45)
    for corner, xx, sign, col in [(a,x,-1,BLUE),(b,z,1,RED)]:
        theta = corner['turn_angle']
        q = corner['selected_control_fraction']
        def outer(k):
            return (xx + sign*d*k*cos(theta), y-d*k*sin(theta))
        def inner(k):
            return (xx - sign*d*k, y)
        controls = [outer(1-j*q) for j in range(3)] + [inner(1-j*q) for j in (2,1,0)]
        f.line([outer(1), (xx,y), inner(1)], GRAY, .6, 'dash')
        f.line([bezier(controls, j/100) for j in range(101)],col,1.25,name='Chuyển tiếp Bézier')
        f.dot(xx, y, 1.1)
        f.label(xx+sign*8,y-6 if sign==1 else y-5,'C₁' if sign==-1 else 'C₂',14,9,True)
        f.dot(*inner(1),1.3)
    f.line([(x+d,y),(z-d,y)],INK,1.1)
    f.line([(116,y+2),(116,124)],INK,.45)
    f.label(116,131,'m = 0,050 m',75,8.5,True)
    f.arrow((69,147),(166,147),GRAY,.6,scale=4)
    f.label(198,147,'Chiều đi',48)
    return f


def quintic():
    f = Figure(2, 191, 'Sáu điểm điều khiển và độ cong trên một chuyển tiếp góc vuông')
    # Rotation around C is irrelevant. Distances on each axis have equal scales.
    pts = [(0,0),(.3,0),(.6,0),(1,.4),(1,.7),(1,1)]
    def loc(pt):
        return (50+94*pt[0], 113-94*pt[1])
    f.line([(18,113),(144,113),(144,4)], GRAY,.6,'dash')
    f.line(list(map(loc,pts)),GRAY,.55,'lgDash')
    f.line([loc(bezier(pts,i/150)) for i in range(151)],INK,1.3,name='Bézier bậc năm')
    for i,(xy,label,dx,dy) in enumerate(zip(pts,('A = P₀','P₁','P₂','P₃','P₄','B = P₅'),
            (-14,0,0,9,9,22),(9,9,9,0,0,0))):
        x,y = loc(xy)
        f.dot(x,y,1.6,INK,'FFFFFF' if i in (1,2,3,4) else INK)
        f.label(x+dx,y+dy,label,32 if i in (0,5) else 15,9,True)
    f.dot(144,113,1.1)
    f.label(151,120,'C',14,9,True)
    f.arrow((17,113),(44,113),lw=.85,scale=4)
    f.label(29,105,'u',15,9,True)
    f.arrow((144,17),(144,3),lw=.85)
    f.label(135,9,'w',16,9,True)
    for x in (50,144):
        f.line([(x,129),(x,138)], GRAY,.4)
    f.arrow((50,134),(144,134),both=True)
    f.label(97,129,'d',14,9,True)
    for y in (19,113):
        f.line([(184 if y==19 else 149,y),(199,y)], GRAY,.45)
    f.arrow((195,19),(195,113),both=True)
    f.label(202,66,'d',12,9,True)
    f.arrow((50,98),(78.2,98),both=True)
    for x in (50,78.2):
        f.line([(x,95),(x,110)], GRAY,.4)
    f.label(64,91,'q',14,9,True)
    f.label(45,29,'κ(0) = κ(1) = 0',80,8.5,True)
    f.label(46,42,'α = 0,30',60,8.5,True)
    # Curvature calculated from the first and second derivative control polygons.
    def derivative(poly):
        return [tuple((len(poly)-1)*(y-x) for x,y in zip(a,b)) for a,b in zip(poly,poly[1:])]
    first = derivative(pts)
    second = derivative(first)
    curve = []
    for i in range(201):
        t = i/200
        u,v = bezier(first,t)
        a,b = bezier(second,t)
        kappa = (u*b-v*a)/hypot(u,v)**3
        curve.append((32+170*t,177-19*kappa))
    f.line([(32,158),(202,158)],LIGHT,.4,'dash')
    f.arrow((32,177),(216,177))
    f.arrow((32,177),(32,142))
    f.line(curve,BLUE,1.05,name='Độ cong theo tham số t')
    f.label(15,146,'κd',20,9,True)
    f.label(25,158,'1',10)
    f.label(25,177,'0',10)
    for x,txt in [(117,'0,5'),(202,'1')]:
        f.line([(x,177),(x,180)])
        f.label(x,184,txt,21)
    f.label(223,177,'t',12,9,True)
    return f


def routes(raw):
    f = Figure(3, 286, 'Đường gốc Theta* trên năm tuyến của cùng một bản đồ kho')
    info = MAP.with_suffix('.yaml').read_text()
    assert 'resolution: 0.05' in info and 'origin:\n- -6.0\n- -4.0\n- 0.0' in info
    with Image.open(MAP) as im:
        assert im.size == (240,160)
        rows = [(len(list(run)),v) for v,run in groupby(im.tobytes()[60::240])]
        assert rows == [(2,0),(8,254),(44,0),(52,254),(44,0),(8,254),(2,0)]
        pattern = [(2,0),(52,254),(12,0),(28,254),(12,0),(28,254),(12,0),(28,254),
                   (12,0),(52,254),(2,0)]
        walls = [(2,0),(236,254),(2,0)]
        for y in range(160):
            expected = [(240,0)] if y<2 or y>=158 else pattern if 10<=y<54 or 106<=y<150 else walls
            assert [(len(list(run)),v) for v,run in groupby(im.tobytes()[y*240:(y+1)*240])] == expected
    for top, group in [(9, ('R01','R04')), (151, ('R02','R03','R05'))]:
        def xy(x,y):
            return 121+15*x,top+60-15*y
        f.shape('Tường kho',31,top,180,120,face='6B7073')
        f.shape('Lối đi',32.5,top+1.5,177,117,face='FFFFFF')
        for x in (-3,-1,1,3):
            for y in (3.5,-1.3):
                f.shape('Kệ',*xy(x-.3,y),9,33,face='B8BDC1')
        for x in range(-6,7,2):
            pos,y = xy(x,-4)
            f.line([(pos,y),(pos,y+2)])
            f.label(pos,y+8,str(x).replace('-','−'),15,7.5)
        for y in range(-4,5,2):
            x,pos = xy(-6,y)
            f.line([(x-2,pos),(x,pos)])
            f.label(x-8,pos,str(y).replace('-','−'),11,7.5)
        f.label(10,top+5,'y (m)',19,7.5,True)
        f.label(224,top+127,'x (m)',21,7.5,True)
        f.label(223,top+8,'(a)' if top==9 else '(b)',18,8.5)
        labels = {'R01':(-2.0,-3.46),'R04':(-4.7,3.42),'R02':(-4.7,-3.42),
                  'R03':(-2,-3.43),'R05':(-4.9,.82)}
        for key,col,style in zip(group,(BLUE,RED,INK),(None,'lgDash','dash')):
            pts = [xy(*pt) for pt in raw[key]['selected_path_xy']]
            f.line(pts, col,1.0,style,name=key+' Theta*')
            f.dot(*pts[0],1.8,col,col)
            x,y = pts[-1]
            f.shape('Đích '+key,x-1.9,y-1.9,3.8,3.8,color=col,lw=.9,face='FFFFFF')
            f.label(*xy(*labels[key]),key,19,8,color=col)
    return f


def tick(v):
    return f'{v:g}'.replace('.',',').replace('-','−')


def axes(f, x, y, xticks, yticks, ylabel, xlabel, panel):
    left, right = x(xticks[0]), x(xticks[-1])
    base, top = y(yticks[0]), y(yticks[-1])
    f.label(10, top-9, panel,17,8.5)
    f.label(left,top-9,ylabel,70,8,True,align='left')
    f.label(right+19,base+9,xlabel.strip(),20,8,True)
    for val in yticks:
        py = y(val)
        if py != base:
            f.line([(left,py),(right,py)],LIGHT if val else GRAY,.4)
        f.line([(left-2,py),(left,py)],lw=.5)
        f.label(left-4,py,tick(val),24,7.5,align='right')
    for val in xticks:
        xx = x(val)
        f.line([(xx,base),(xx,base+2)],lw=.5)
        f.label(xx,base+9,tick(val),14,7.5)
    f.line([(left,top),(left,base),(right,base)],lw=.55)


def trace(trials):
    f = Figure(4, 226, 'Quỹ đạo và vận tốc góc trong cùng vùng rẽ R02 với Theta*')
    x = lambda v: 30+(v-.8)*88
    y = lambda v: 98-(v-.5)*175
    time = lambda t: 30+(t-27)*176/7
    omega = lambda v: 210-(v+.12)*530
    axes(f,x,y,[.8,1.2,1.6,2,2.4,2.8],[.5,.6,.7,.8,.9],'y (m)','  x (m)','(a)')
    axes(f,time,omega,list(range(27,35)),[-.12,-.08,-.04,0,.02],'ω (rad/s)','  t (s)','(b)')
    for method, col, dash, pos, label in [('constrained',INK,'lgDash',73,'Constrained'),
                                          ('pstmo',BLUE,None,151,'PSTMO')]:
        data = trials[method]
        assert data['state_trace_fields'] == ['time_s','x_m','y_m','yaw_rad','linear_mps','angular_radps']
        points = [p for p in data['ground_truth_state_trace'] if .8 <= p[1] <= 2.8]
        assert all(27<=p[0]<=34 and .5<=p[2]<=.9 and -.12<=p[5]<=.02 for p in points)
        assert (len(points),round(max(abs(p[5]) for p in points),3)) == (
            (189,.112) if method=='constrained' else (188,.053))
        f.line([(x(p[1]),y(p[2])) for p in points],col,1,dash,name=label+' — quỹ đạo')
        f.line([(time(p[0]),omega(p[5])) for p in points],col,.85,dash,name=label+' — vận tốc góc')
        f.line([(pos,8),(pos+15,8)],col,1,dash)
        f.label(pos+19,8,label,48,8,color=col,align='left')
    return f


def joint():
    groups = {}
    with BLOCKS.open(encoding='utf-8-sig') as fp:
        for row in csv.DictReader(fp):
            key = (row['scenario'],row['planner'])
            groups.setdefault(key,{})[row['metric']] = float(row['pstmo_minus_constrained'])
    data = [(g['execution_time_s'],1000*g['tracking_rmse_m'],g['planned_footprint_clearance_min_m'])
            for g in groups.values()]
    assert len(data)==25 and sum(t<0 and e<0 for t,e,c in data)==18
    assert sum(t<0 and e<0 and c<0 for t,e,c in data)==11
    f = Figure(5, 287, 'Chênh lệch PSTMO so với Constrained trên 25 nhóm tuyến và bộ lập kế hoạch')
    x = lambda t: 30+(t+8.4)*20
    y = lambda e: 244-(e+13)*12.5
    f.label(4,8,'ΔRMSE (mm)',70,8.5,align='left')
    f.label(122,267,'ΔT (s)',38,8.5,True)
    for v in (-8,-6,-4,-2,0,1):
        f.line([(x(v),19),(x(v),247)],GRAY if v==0 else LIGHT,.65 if v==0 else .3)
        f.label(x(v),253,tick(v),15,8)
    for v in range(-12,5,2):
        f.line([(27,y(v)),(226,y(v))],GRAY if v==0 else LIGHT,.65 if v==0 else .3)
        f.label(19,y(v),tick(v),15)
    f.line([(30,19),(30,244),(226,244)])
    def marker(xx, yy, smaller, lab):
        if smaller:
            f.line([(xx,yy-1.95),(xx-1.75,yy+1.4),(xx+1.75,yy+1.4)],None,face=RED,name=lab)
        else:
            f.shape(lab,xx-1.5,yy-1.5,3,3,'ellipse',BLUE,.75,'FFFFFF')
    centers = [(x(t),y(e)) for t,e,_ in data]
    assert min(hypot(a-c,b-d) for i,(a,b) in enumerate(centers)
               for c,d in centers[:i]) > 5
    for key,(t,e,c) in zip(groups,data):
        marker(x(t), y(e), c<0, ' / '.join(key))
    marker(14,279,True,'Giảm')
    f.label(20,279,'Khoảng hở giảm',60,8,align='left')
    marker(101,279,False,'Không giảm')
    f.label(107,279,'Khoảng hở tăng hoặc giữ nguyên',122,8,align='left')
    return f


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def figures():
    evidence = json.loads((BASE / 'verification.json').read_text())
    case = ROOT / evidence['example']['file']
    assert digest(BLOCKS)==evidence['inputs'][str(BLOCKS.relative_to(ROOT))]
    manifest = WAREHOUSE / 'audit_manifest.json'
    historic = {e['path']:e['sha256'] for e in json.loads(manifest.read_text())['files']}
    matrix = WAREHOUSE / 'all_125_trials.csv'
    sources = [BASE / 'verification.json',case,BLOCKS,manifest,matrix,MAP,MAP.with_suffix('.yaml')]
    raw, compare = {}, {}
    hashes = set()
    with matrix.open(encoding='utf-8-sig') as fp:
        for row in csv.DictReader(fp):
            if row['planner']!='ThetaStar':
                continue
            name, key = row['method'], row['route_id']
            if name!='raw' and not (key=='R02' and name in ('pstmo','constrained')):
                continue
            path = ROOT / row['source']
            assert digest(path)==historic[row['source']],path
            sources.append(path)
            data = json.loads(path.read_text())
            if key == 'R02':
                hashes.add(row['raw_path_sha256'])
            if name=='raw':
                raw[key] = data
            else:
                compare[name] = data
    assert len(raw)==5 and len(compare)==2 and len(hashes)==1
    return [shared(case),quintic(),routes(raw),trace(compare),joint()], sources


CAPTIONS = [
    'Hai góc đầu của R01 với Theta*, lần lặp 1. Cạnh chung được xoay về phương ngang. '
    '(a) Hai phần cắt ưu tiên chồng lấn 0,740 m. (b) Hai chuyển tiếp được chọn nối với nhau '
    'qua đoạn thẳng dài 0,050 m. Nét đứt chỉ đường sau tiền xử lý.',
    'Chuyển tiếp Bézier tại góc vuông với q = 0,30d. Đường liền nối A và B, nét đứt nối '
    'các điểm điều khiển. Đồ thị dưới biểu diễn độ cong không thứ nguyên κd theo tham số t. '
    'Độ cong bằng không ở cả hai đầu.',
    'Năm đường gốc Theta* trên cùng bản đồ. Hai ô dùng chung tỷ lệ để tách các tuyến trùng '
    'điểm đầu hoặc đích. Chấm đặc chỉ điểm xuất phát, ô vuông rỗng chỉ đích. Các vùng xám là vật cản.',
    'R02 với Theta* trong ma trận khảo sát. (a) Quỹ đạo thực thi qua vùng rẽ, hai trục khác tỷ lệ. '
    '(b) Vận tốc góc của cùng các mẫu, chưa lọc. Thời gian tính từ đầu từng lượt.',
    'Chênh lệch PSTMO trừ Constrained theo (9). Mỗi điểm là một nhóm tuyến–bộ lập kế hoạch. '
    'Các điểm bên trái trục đứng và dưới trục ngang cùng giảm thời gian và RMSE. '
    'Ký hiệu thể hiện thay đổi khoảng hở nhỏ nhất trên đường tham chiếu.'
]


def xml(element):
    return ET.tostring(element, encoding='UTF-8', xml_declaration=True, standalone=True)


def body_text(p):
    return ''.join(p.xpath('./w:r/w:t/text()', namespaces=NS))


def revise(tree, charts):
    # Indices refer only to top-level paragraphs of the hash-locked source DOCX.
    paragraphs = tree.find(tag('w:body')).findall(tag('w:p'))
    def remove(i):
        p = paragraphs[i]
        p.getparent().remove(p)

    def edit(i, fn):
        runs = paragraphs[i].findall('./w:r/w:t', NS)
        assert len(runs) == 1, i
        runs[0].text = fn(runs[0].text)

    original = [i for i,p in enumerate(paragraphs) if p.find('.//w:drawing',NS) is not None]
    assert len(original)==20
    retained = [9,46,95,279,316]
    for index, i in enumerate(original, 1):
        assert body_text(paragraphs[i+1]).startswith(f'Hình {index}.')
        if i not in retained:
            remove(i)
            remove(i+1)
            continue
        k = retained.index(i)
        drawing = paragraphs[i].find('.//w:drawing', NS)
        drawing.getparent().replace(drawing, charts[k].drawing)
        edit(i+1, lambda _: f'Hình {k+1}. '+CAPTIONS[k])
    edit(35, lambda s: s.split(' Hình 2')[0])
    edit(41, lambda s: s.replace('Hình 3', 'Hình 2'))
    edit(84, lambda s: s.replace('Hình 4 và Bảng I phân biệt','Bảng I phân biệt'))
    edit(94, lambda s: s.replace('Hình 5','Hình 3'))
    for i in (133,157,205,229,262):
        remove(i)
    edit(141, lambda s: s.split(' Hình 7')[0])
    edit(176, lambda s: s.split(' Kết quả của từng')[0])
    edit(183, lambda s: 'Trên đường chữ U, cần phân biệt hai điều kiện. Các chuyển tiếp phải ghép được '
         'trên các cạnh giữa hai góc. Sau khi đi qua chuỗi góc, robot còn phải dừng đúng tư thế đích.')
    edit(189, lambda s: s.replace('Hình 11 đánh dấu riêng kết quả này.', 'Bảng XXIII ghi riêng kết quả này.'))
    last = paragraphs[235].findall('./w:r/w:t',NS)[-1]
    last.text = last.text.split(' Hình 15')[0]
    edit(278, lambda _: 'Để đối chiếu chuyển động của robot với thay đổi hướng đi, Hình 4 ghép '
         'quỹ đạo thực thi và vận tốc góc qua cùng vùng rẽ của R02 với Theta*. Đồ thị dùng '
         'các mẫu có hoành độ từ 0,8 đến 2,8 m của PSTMO và Constrained trong ma trận khảo sát.')
    edit(281, lambda _: 'Trong đoạn này, trị tuyệt đối lớn nhất của vận tốc góc là 0,053 rad/s '
         'với PSTMO và 0,112 rad/s với Constrained. Đây là cực đại cục bộ của một lượt cho mỗi phương án. '
         'Trên toàn tuyến R02 với Theta*, PSTMO hoàn thành trong 55,764 s, nhanh hơn Constrained '
         '0,939 s nhưng chậm hơn Simple 0,636 s. Chênh lệch tại một vùng rẽ chưa giải thích được '
         'chênh lệch thời gian của cả hành trình.')
    first = paragraphs[307].find('./w:r/w:t',NS)
    first.text = first.text.replace('Hình 18 cho thấy thời gian','Thời gian')
    for i in (315,335):
        edit(i,lambda s:s.replace('Hình 19','Hình 5'))
    edit(330, lambda s: s.split('đích. ',1)[1])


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
                        elem.text = 'PSTMO Journal ver14'
                    if key == 'revision':
                        elem.text = '14'
                data = xml(props)
            dst.writestr(info,data)
    return out.getvalue()


def verify(data):
    with ZipFile(SRC) as old, ZipFile(BytesIO(data)) as new:
        assert not new.testzip()
        assert not any(part.startswith('word/media/') for part in new.namelist())
        orig = ET.fromstring(old.read('word/document.xml'))
        final = ET.fromstring(new.read('word/document.xml'))
        equations = final.xpath('//w:body/w:p[.//m:oMath]/w:r/w:t/text()',
                                namespaces={**NS,'m':'http://schemas.openxmlformats.org/officeDocument/2006/math'})
        assert re.findall(r'\((\d+)\)', ''.join(equations)) == list('123456789')
        for name,n in [('tbl',23),('tc',696),('oMath',12),('sectPr',2)]:
            def elements(doc):
                return [ET.tostring(x, method='c14n', exclusive=True) for x in
                        doc.xpath('//*[local-name()=$name]',name=name)]
            assert len(elements(orig))==n and elements(orig)==elements(final),name
        def paragraphs(tree):
            return [body_text(p) for p in tree.findall('w:body/w:p',NS)]
        before, after = paragraphs(orig), paragraphs(final)
        head = 'TÀI LIỆU THAM KHẢO'
        assert before[before.index(head):] == after[after.index(head):]
        assert len(after)-after.index(head)==55
        assert re.findall(r'\[\d+\]', ' '.join(before))==re.findall(r'\[\d+\]', ' '.join(after))
        assert [p for p in after if re.match(r'^Hình \d+\.',p)] == [
            f'Hình {i}. {text}' for i,text in enumerate(CAPTIONS,1)]
        mentions = re.findall(r'Hình (\d+)', ' '.join(after))
        assert set(mentions)==set('12345') and min(mentions.count(i) for i in mentions)>=2
        assert len(final.findall('.//wpg:wgp',NS))==5
        assert not final.findall('.//a:blip',NS)
        ids = final.xpath('//wps:cNvPr/@id', namespaces=NS)
        assert len(ids)==len(set(ids))
        return {'word_groups':5,'shapes':len(ids),'text_boxes':len(final.findall('.//wps:txbx',NS)),
                'tables':23,'numbered_equations':9,'references':54,'raster_images':0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    assert digest(SRC)=='4d6096d64993570bf9c368a15ea68f862229ab36cd904357c9133029ac8cb5ce'
    charts, sources = figures()
    data = package(charts)
    stats = verify(data)
    audit = dict(stats, word_sha256=sha256(data).hexdigest(),
                 inputs={str(p.relative_to(ROOT)):digest(p) for p in [SRC,Path(__file__).resolve(),*sources]})
    if args.check:
        assert DEST.read_bytes()==data and json.loads(AUDIT.read_text())==audit
    else:
        if DEST.exists() and (not AUDIT.exists() or digest(DEST)!=json.loads(AUDIT.read_text())['word_sha256']):
            raise SystemExit('Word file changed outside builder. Preserve manual edits first.')
        DEST.write_bytes(data)
        AUDIT.write_text(json.dumps(audit,indent=2)+'\n')
    print(stats)


if __name__ == '__main__':
    main()
