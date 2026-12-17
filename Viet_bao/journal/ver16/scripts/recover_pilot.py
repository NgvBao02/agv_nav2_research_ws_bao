"""One-time preservation of three unfinished launches at the shared shutdown."""
from pathlib import Path
import hashlib,json,sys
base=Path(sys.argv[1])
jobs=json.loads((base/'plan.json').read_text())['jobs']
archive=base/'interrupted_attempts'
archive.mkdir(exist_ok=False)
out=[]
for i in (21,34,47):
    path=base/jobs[i]['key']
    source=next(path.glob('*/*_pstmo.json'))
    rec=json.loads(source.read_text())
    assert not (path/'run.json').exists() and 'repetition' not in rec and 'configuration_sha256' not in rec
    assert rec['generated_at_utc'].startswith('2026-12-17T09:49:56.')
    out.append(dict(job=i,error=rec['error'],time=rec['generated_at_utc'],
        sha256={str(p.relative_to(base)):hashlib.sha256(p.read_bytes()).hexdigest()
         for p in path.glob('**/*') if p.is_file()}))
    path.rename(archive/path.name)
(archive/'record.json').write_text(json.dumps(out,indent=2)+'\n')
