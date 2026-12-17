"""End-to-end checks for the archived study, run after unpack in a clean clone."""
from pathlib import Path
import csv
import hashlib
import json
import re
import subprocess
import sys
from zipfile import ZipFile

from lxml import etree

O = Path(__file__).resolve().parents[1]
R = O.parents[2]
E = O / 'evidence'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

for name in ('simple', 'theta', 'pilot'):
    target = R / ('results/pstmo_' + name + '_ver16_20261217')
    subprocess.run([sys.executable, O/'scripts/archive.py', 'check', target], check=True)
    if name == 'pilot':
        assert json.loads((target/'plan.json').read_text())['overlay_sha256'] == digest(target/'sources.json')
        for file in ('replay.cpp', 'pilot_overlay.py', 'run_pilot.py'):
            assert digest(target/file) == digest(O/'scripts'/file)

for file in O.glob('*.md'):
    for url in re.findall(r'\]\(([^)]*)\)', file.read_text()):
        if not url.startswith('http'):
            assert (file.parent/url.split('#')[0]).exists(), (file, url)

for batch, count, checks in [('archive',375,16500),('simple',125,5500),('theta',20,836),('pilot',59,2596)]:
    with (E/(batch+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r['source'] for r in rows}) == count
    assert sum(int(r['check_count']) for r in rows) == checks
    for r in rows:
        assert digest(R/r['source']) == r['sha'], r['source']
    print(batch, count, checks)

with ZipFile(next(O.glob('PSTMO*.docx'))) as word:
    tree = etree.fromstring(word.read('word/document.xml'))
    for elem, n in [('wgp',18),('wsp',1905),('tbl',23),('oMath',24)]:
        assert len(tree.xpath(f'//*[local-name()="{elem}"]')) == n, elem

text = subprocess.check_output(['pdftotext', '-layout', next(O.glob('PSTMO*.pdf')), '-']).decode()
assert '\ufffd' not in text
for n in range(1,19):
    assert re.search(rf'Hình\s+{n}\.',text), n
for key in ('33,1%', '1.565/4.730', '2,857', '3,381', '0,100332', '0,422', '2,030', '0,791'):
    assert key in text, key
print('Verified fingerprints, links, Word objects and PDF content')
