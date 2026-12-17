"""Lossless snapshots of the three VER16 supplements. All source files stay in place."""
import hashlib,json,sys,tarfile,shutil
from pathlib import Path
base=Path(sys.argv[2]).resolve()
assert base.name in {'pstmo_simple_ver16_20261217','pstmo_theta_ver16_20261217','pstmo_pilot_ver16_20261217'}
blob=base/'trials.tar.gz'
index=base/'sha256.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1]=='pack':
    roots=sorted(p for p in base.iterdir() if p.is_dir())
    assert roots
    files=sorted(p for d in roots for p in d.rglob('*') if p.is_file())
    checksums={str(p.relative_to(base)):digest(p) for p in files}
    with tarfile.open(blob,'x:gz',compresslevel=4) as arc:
        for p in files:arc.add(p,arcname=str(p.relative_to(base)),recursive=False)
    index.write_text(json.dumps({'archive':digest(blob),'files':checksums},indent=2)+'\n')
    # The archive remains tracked. Ignore only its extracted directories.
    (base/'.gitignore').write_text(''.join('/'+d.name+'/\n' for d in roots))
record=json.loads(index.read_text())
assert digest(blob)==record['archive']
with tarfile.open(blob,'r:gz')as arc:
    found=set()
    for member in arc:
        assert member.isfile() and member.name not in found
        found.add(member.name)
        p=base/member.name
        assert p.resolve().is_relative_to(base)
        contents=arc.extractfile(member).read()
        assert hashlib.sha256(contents).hexdigest()==record['files'][member.name]
        if sys.argv[1]=='unpack' and not p.exists():
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb')as f:f.write(contents)
        if p.exists():assert digest(p)==record['files'][member.name]
    assert found==set(record['files'])
print(base.name,len(found),blob.stat().st_size)
