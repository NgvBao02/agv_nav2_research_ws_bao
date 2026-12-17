"""Fingerprint the chosen pipeline and source records, check reference metadata."""
from pathlib import Path
import hashlib,subprocess as sp,csv,re,json,urllib.request,concurrent.futures
from zipfile import ZipFile
from lxml import etree as et
O=Path(__file__).resolve().parents[1]
E=O/'evidence'
R=O.parents[2]
def hash_(x):return hashlib.sha256(x).hexdigest()
def git(*args):return sp.check_output(['git',*args],cwd=R)
files=git('ls-tree','-r','--name-only','ef21273','src','tools').decode().splitlines()
files=[f for f in files if (f.startswith('src/adaptive_pivot_g2') and 'rviz' not in f or f.startswith('src/vacuum_robot_gazebo/') and re.search(r'(model.sdf|urdf|config/|launch/|warehouse_cross_aisles)',f) or f.startswith('tools/') and re.search('journal|cross_aisle|repeatability',f)) and f.endswith(('.py','.cpp','.hpp','.xml','.txt','.yaml','.sdf','.urdf','.xacro','.pgm','.bash'))]
with (E/'sources.csv').open('w') as out:
    w=csv.writer(out,lineterminator="\n")
    revisions=['c13caa9','63e9c9b','7602317','1a1164e','ef21273']
    w.writerow(['path']+revisions+['working_copy'])
    maps=[{s.split('\t')[1]:s.split()[2] for s in git('ls-tree','-r',v,'src','tools').decode().splitlines()} for v in revisions]
    for f in files:
        w.writerow([f]+[m.get(f,'') for m in maps]+[git('hash-object',f).decode().strip()])
with ZipFile(next((O.parent/'ver15').glob('PSTMO*.docx'))) as z:
    xml=et.fromstring(z.read('word/document.xml'))
    paragraphs=[''.join(p.xpath('./w:r/w:t/text()',namespaces=xml.nsmap)) for p in xml.find('w:body',xml.nsmap).findall('w:p',xml.nsmap)]
    refs=paragraphs[paragraphs.index('TÀI LIỆU THAM KHẢO')+1:]
base=R/'REFERENCES/VER12'
def review(r):
    file=base/r['filename']
    n=int(r['number'])
    assert file.exists() and refs[n-1].startswith(f'[{n}]')
    if r['source_sha256']:assert hash_(file.read_bytes())==r['source_sha256']
    a=dict(index=n,file=file.name,sha=hash_(file.read_bytes()),reference=refs[n-1],url=r['source_url'])
    if file.suffix=='.pdf':
        txt=sp.run(['pdftotext','-f','1','-l','3',file,'-'],capture_output=True).stdout.decode(errors='replace')
        a['text_layer_chars']=len(txt.strip())
        a['preview']=' '.join(txt.split())[:105]
    doi=re.search(r'10\.\d{4,9}/[^\s]+',a['reference'])
    if doi:
        import time
        time.sleep(1.3)
        a['doi']=doi[0].rstrip('.,')
        prior=E/'references.json'
        if prior.exists():
            entry=json.loads(prior.read_text())[n-1]
            if 'crossref_title' in entry and entry['reference']==a['reference']:return entry
        try:
            api='https://api.crossref.org/works/'+a['doi']
            obj=json.load(urllib.request.urlopen(api,timeout=10))['message']
            a['crossref_title']=obj.get('title',[''])[0]
            a['crossref_year']=obj['issued']['date-parts'][0][0]
        except Exception as exc:a['unconfirmed']=str(exc)
    return a
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
    data=list(pool.map(review,csv.DictReader((base/'REFERENCE_MANIFEST_VER12.csv').open(encoding='utf-8-sig'))))
(E/'references.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(len(files),len(data),sum('doi'in d for d in data),sum('crossref_title'in d for d in data))
