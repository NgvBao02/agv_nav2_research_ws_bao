"""Rebuild ver13 from the locked ver12 DOCX and existing repeatability records."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile

from docx import Document
from docx.shared import Mm
from lxml import etree
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Viet_bao/journal/ver13'
SRC = OUT.parent / 'ver12/PSTMO_JOURNAL_VER12_FULL_MANUSCRIPT.docx'
WORD = OUT / 'PSTMO_JOURNAL_VER13_FULL_MANUSCRIPT.docx'
DATA = ROOT / 'results/pstmo_journal_repeatability_20261011'
AN = DATA / 'analysis'
AUDIT = OUT / 'verification.json'
EDITS = OUT / 'revision.md'
T, E, C = 'execution_time_s', 'tracking_rmse_m', 'planned_footprint_clearance_min_m'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def table(name):
    with (AN / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def evidence():
    """Reconcile the paired means, plot coordinates and local DP state counts."""
    baseline = read(SRC.parent / 'evidence_audit.json')
    assert sha(SRC) == baseline['docx_sha256'] == '91b5ef3caeee63c9ac5cc5b27dd8d3ef1687a47fb19e8b83bd1ea9c6acc30b82'
    assert sha(DATA / 'study_manifest.json') == baseline['manifest_sha256']
    assert sha(AN / 'aggregate.json') == baseline['aggregate_sha256']
    agg = read(AN / 'aggregate.json')
    assert not agg['audit_issues']
    pairs = defaultdict(dict)
    logs, counts = {}, Counter()
    example = None
    for row in table('trial_metrics.csv'):
        group = (row['scenario'], row['planner'])
        pair = pairs[group, int(row['repetition'])]
        assert row['method'] not in pair
        pair[row['method']] = row
        if row['method'] != 'pstmo':
            continue
        rel = Path(row['_source']).with_suffix('.diagnostics.json')
        assert (ROOT / rel).resolve().is_relative_to(DATA)
        event = read(ROOT / rel)['events'][-1]
        assert event['final_invariants_verified'] and event['method'] == 'pstmo'
        logs[str(rel)] = sha(ROOT / rel)
        corners = event['corner_search']
        sizes = [x['states'] for x in corners]
        assert sum(sizes) == event['dp_states']
        total = sum(a*b for a, b in zip(sizes, sizes[1:]))
        ok = event['compatible_edges']
        assert 0 < ok < total
        counts.update(states=sum(sizes), combinations=total, compatible=ok,
                      excluded=total-ok, transitions=event['g2_transitions'],
                      pivots=event['pivots'], paths_with_pivot=int(event['pivots'] > 0))
        if group == ('cross_aisle_transfer', 'ThetaStar') and row['repetition'] == '1':
            a, b = corners[:2]
            assert a['states'] == b['states'] == 3 and a['pivot_safe'] and b['pivot_safe']
            assert a['preferred_trim'] == b['preferred_trim'] == .8
            assert a['selected_trim'] == b['selected_trim'] == .405116
            assert a['outgoing_length'] == b['incoming_length'] == .860233
            assert event['segment_margin'] == .05
            example = dict(file=str(rel), length=a['outgoing_length'], preferred=a['preferred_trim'],
                           selected=a['selected_trim'], margin=event['segment_margin'])
    assert example and len(logs) == len(pairs) == 125
    assert counts == dict(states=2005, combinations=4730, compatible=3165,
                          excluded=1565, transitions=680, pivots=10, paths_with_pivot=5)
    valid = defaultdict(list)
    for (group, _), pair in pairs.items():
        p, c = pair['pstmo'], pair['constrained']
        assert p['raw_path_sha256'] == c['raw_path_sha256']
        assert p['configuration_sha256'] == c['configuration_sha256'] == agg['configuration_sha256']
        if p['success'] == c['success'] == 'True':
            valid[group].append((p, c))
    assert len(valid) == 25 and sum(map(len, valid.values())) == 118
    blocks = defaultdict(dict)
    for row in table('block_differences.csv'):
        key = (row['scenario'], row['planner'])
        metric = row['metric']
        delta = float(row['pstmo_minus_constrained'])
        assert len(valid[key]) == int(row['paired_repetitions'])
        assert abs(delta - fmean(float(p[metric])-float(c[metric]) for p, c in valid[key])) < 1e-12
        blocks[key][metric] = delta
    means = {}
    for metric, result in agg['metrics'].items():
        means[metric] = [fmean(fmean(float(pair[i][metric]) for pair in group)
                               for group in valid.values()) for i in (1, 0)]
        assert abs(means[metric][1]-means[metric][0]-result['mean_block_difference_pstmo_minus_constrained']) < 1e-10
    assert [round(v, 3) for v in means[T]] == [47.237, 44.380]
    assert [round(v*1000, 3) for v in means[E]] == [25.695, 22.710]
    joint = [v for v in blocks.values() if v[T] < 0 and v[E] < 0]
    assert len(joint) == 18 and sum(v[C] < 0 for v in joint) == 11
    assert sum(v[C] > 0 for v in joint) == 5 and sum(v[C] == 0 for v in joint) == 2
    assert sum(v[T] < 0 < v[E] for v in blocks.values()) == 6
    last = blocks['cross_to_picking_turn', 'ThetaStar']
    assert (round(last[T], 3), round(last[E]*1000, 3)) == (.662, -1.971)
    assert [round(blocks['cross_aisle_transfer', p][C]*1000) for p in ('NavFnAStar','NavFnDijkstra')] == [50,-150]
    audit = dict(dp=counts, example=example, diagnostic_count=len(logs),
                 diagnostic_set_sha256=hashlib.sha256(json.dumps(logs, sort_keys=True).encode()).hexdigest(),
                 equal_block_means_constrained_then_pstmo=means, both_lower=len(joint),
                 clearance_in_joint=dict(lower=11, higher=5, equal=2),
                 paired_successes=118, groups=25, simulations_run=False, tests_reestimated=False)
    return blocks, audit


def canvas(height):
    image = Image.new('RGB', (1500, height), 'white')
    draw = ImageDraw.Draw(image)
    fonts = Path.home() / '.local/share/fonts/pstmo-times'
    def label(x, y, text, size=48, anchor='mm', color='#182532', bold=False):
        font = ImageFont.truetype(str(fonts / ('Timesbd.TTF' if bold else 'Times.TTF')), size)
        draw.text((x, y), text, font=font, anchor=anchor, fill=color)
    return image, draw, label


def trim_chart(case):
    im, d, label = canvas(799)
    left, right = 67, 1433
    blue, orange, ink = '#195486', '#a34816', '#213343'
    def bar(a, b, y, color, text):
        d.rectangle((a, y-42, b, y+42), fill=color)
        label((a+b)/2, y, text, color='white', bold=True)
    scale = (right-left) / case['length']
    long = round(case['preferred']*scale)
    short = round(case['selected']*scale)
    label(750, 50, 'Chiều dài cạnh chung  0,860 m', 53, bold=True)
    d.line((left, 111, right, 111), fill=ink, width=5)
    for x in (left, right):
        d.line((x, 89, x, 717), fill='#8997a2', width=3)
    label(750, 173, '(a) Hai phần cắt ưu tiên', 49, bold=True)
    bar(left, left+long, 281, blue, 'Góc 1     0,800 m')
    bar(right-long, right, 380, orange, 'Góc 2     0,800 m')
    d.line((right-long, 430, right-long, 453, left+long, 453, left+long, 430), fill=ink, width=4)
    label(750, 496, 'Phần chồng lấn  0,740 m')
    label(750, 586, '(b) Hai phần cắt được chọn', 49, bold=True)
    bar(left, left+short, 679, blue, 'Góc 1     0,405 m')
    bar(right-short, right, 679, orange, 'Góc 2     0,405 m')
    d.line((750, 671, 750, 728), fill=ink, width=4)
    label(750, 757, 'Đoạn thẳng còn lại  0,050 m', 45)
    return im


def scatter(blocks):
    im, d, label = canvas(1150)
    def x(v):
        return round(165+(v+8.25)*131)
    def y(v):
        return round(70+(5-v)*46)
    def point(a, b, lower):
        if lower:
            d.polygon([(a,b-20),(a-20,b+16),(a+20,b+16)], fill='#a34816', outline='white', width=2)
        else:
            d.ellipse((a-16,b-16,a+16,b+16), fill='white', outline='#195486', width=7)
    for tick in (-8,-6,-4,-2,0,1):
        d.line((x(tick),70,x(tick),y(-13)), fill='#354557' if not tick else '#d7dee3', width=5 if not tick else 2)
        label(x(tick),944,str(tick).replace('-', '−'),43)
    for tick in range(-12,5,2):
        d.line((165,y(tick),x(1.5),y(tick)),fill='#354557' if not tick else '#d7dee3',width=5 if not tick else 2)
        label(143,y(tick),str(tick).replace('-', '−'),43,'rm')
    label(160,31,'ΔRMSE (mm)',47,'lm',bold=True)
    label(806,1015,'Δ thời gian thực thi (s)',49,bold=True)
    for values in blocks.values():
        point(x(values[T]), y(1000*values[E]), values[C] < 0)
    point(85,1100,True)
    label(122,1100,'Khoảng hở giảm',45,'lm')
    point(697,1100,False)
    label(734,1100,'Khoảng hở tăng hoặc giữ nguyên',45,'lm')
    return im


def compose(blocks, report):
    doc = Document(SRC)
    paragraphs = doc.paragraphs
    assert len(paragraphs) == 386
    changes = re.split(r'^@(\w+)\n', EDITS.read_text(), flags=re.M)
    edits = dict(zip(changes[1::2], (v.strip() for v in changes[2::2])))
    assert len(edits) == len(changes)//2
    for index, para in enumerate(paragraphs):
        if str(index) in edits:
            value = edits.pop(str(index))
            if value == '-':
                para._p.getparent().remove(para._p)
            elif index < 2:
                para.runs[0].text = value
            else:
                para.clear()
                for part in re.split(r'(Eκ,exec|Eκ)', value):
                    if part.startswith('Eκ'):
                        para.add_run('E').italic = True
                        para.add_run(part[1:]).font.subscript = True
                    else:
                        para.add_run(part)
        elif 'Hình ' in para.text:
            for run in para.runs:
                if 'Hình ' in run.text:
                    run.text = re.sub(r'Hình (\d+)', lambda m: 'Hình '+str(int(m[1])+1+(int(m[1])==18)), run.text)
        if para.style.name.startswith('Heading'):
            para.paragraph_format.keep_with_next = True

    def insert(anchor, keys):
        for key in keys.split():
            style = paragraphs[290].style if key.endswith('h') else paragraphs[4].style
            p = paragraphs[anchor].insert_paragraph_before(edits.pop(key), style)
            if key.endswith('h'):
                p._p.get_or_add_pPr().get_or_add_numPr().get_or_add_numId().val = 0
                p.paragraph_format.keep_with_next = True

    def add_chart(anchor, number, chart):
        buffer = io.BytesIO()
        chart.save(buffer, format='PNG')
        line = paragraphs[anchor].insert_paragraph_before(style='Normal')
        line.paragraph_format.keep_with_next = True
        line.alignment = 1
        pic = line.add_run().add_picture(buffer, width=Mm(83))
        cap = edits.pop('figure'+str(number))
        pic._inline.docPr.set('descr', cap)
        legend = paragraphs[anchor].insert_paragraph_before(cap, 'figure caption')
        legend._p.get_or_add_pPr().get_or_add_numPr().get_or_add_numId().val = 0
        legend.paragraph_format.keep_together = True
        legend.paragraph_format.keep_with_next = False

    add_chart(9, 1, trim_chart(report['example']))
    insert(11, '10a')
    insert(68, '67a')
    insert(110, '109a')
    insert(291, '290a 290b 290h')
    insert(307, '307h 307a')
    add_chart(307, 19, scatter(blocks))
    insert(307, '307b 307c')
    insert(322, '321a 321b 321h')
    assert not edits, edits
    props = doc.core_properties
    props.title = paragraphs[0].text.replace('\n', ' ')
    props.subject = 'PSTMO Journal ver13'
    props.language = 'vi-VN'
    props.revision = 13
    props.modified = datetime(2026, 12, 17, tzinfo=timezone.utc)
    raw = io.BytesIO()
    doc.save(raw)
    # Preserve every template part except metadata, body and its media relationships.
    final = io.BytesIO()
    with ZipFile(SRC) as src, ZipFile(raw) as edited, ZipFile(final, 'w') as out:
        for item in src.infolist():
            part = item.filename
            origin = edited if part in ('word/document.xml', 'word/_rels/document.xml.rels', 'docProps/core.xml') else src
            out.writestr(item, origin.read(part))
        new = sorted(set(edited.namelist())-set(src.namelist()))
        assert len(new) == 2
        for part in new:
            assert part.startswith('word/media/')
            info = edited.getinfo(part)
            info.date_time = (2026, 12, 17, 0, 0, 0)
            out.writestr(info, edited.read(part))
    return final.getvalue()


def verify(output):
    doc = Document(io.BytesIO(output))
    text = [p.text for p in doc.paragraphs]
    ref = text.index('TÀI LIỆU THAM KHẢO')
    assert text[ref:] == [p.text for p in Document(SRC).paragraphs[331:]]
    cites = re.findall(r'\[(\d+)\]', '\n'.join(text[:ref]))
    assert list(dict.fromkeys(map(int, cites))) == list(range(1,55))
    assert len(doc.inline_shapes) == 20
    for n in range(1,21):
        assert sum(p.startswith(f'Hình {n}.') for p in text) == 1
        assert len(re.findall(rf'Hình {n}\b', '\n'.join(text))) > 1, n
    def nodes(file, tag):
        with ZipFile(file) as z:
            tree = etree.fromstring(z.read('word/document.xml'))
            return [etree.tostring(el, method='c14n', exclusive=True)
                    for el in tree.xpath('//*[local-name()=$name]', name=tag)]
    for tag, n in [('tbl',23),('tc',696),('oMath',12),('sectPr',2)]:
        orig = nodes(SRC, tag)
        assert len(orig) == n and orig == nodes(io.BytesIO(output), tag), tag
    pictures = nodes(io.BytesIO(output), 'drawing')
    assert all(pic in pictures for pic in nodes(SRC, 'drawing'))
    assert len([p for p in doc.paragraphs if p.style.name == 'Scientific Equation' and '(' in p.text]) == 9


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    blocks, report = evidence()
    data = compose(blocks, report)
    verify(data)
    report['inputs'] = {str(path.relative_to(ROOT)):sha(path) for path in
                        [SRC, EDITS, Path(__file__).resolve(), DATA/'study_manifest.json',
                         AN/'aggregate.json', AN/'trial_metrics.csv', AN/'block_differences.csv']}
    report['word_sha256'] = hashlib.sha256(data).hexdigest()
    if args.check:
        assert WORD.read_bytes() == data and read(AUDIT) == report
    else:
        if WORD.exists() and (not AUDIT.exists() or sha(WORD) != read(AUDIT)['word_sha256']):
            raise SystemExit('Manual changes detected. Preserve the edited Word file separately.')
        WORD.write_bytes(data)
        AUDIT.write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')
    print('Verified ver13, 23 tables, 20 figures, 9 numbered equations, 54 references.', report['word_sha256'])


if __name__ == '__main__':
    main()
