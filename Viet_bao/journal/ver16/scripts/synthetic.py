"""Create a compact, reproducible record of injected faults from the replay."""
import json,sys
from pathlib import Path
E=Path(__file__).resolve().parents[1]/'evidence'
rows=list(map(json.loads,open(sys.argv[1])))
subset=[{k:r[k]for k in ('J','checks','choice','exception','id','mode','ok')if k in r}
        for r in rows if r['mode']in ('dp','equal')]
assert len(subset)==2 and not subset[0]['ok'] and subset[1]['ok']
assert 'injected_test_veto' in subset[0]['exception'] and subset[0]['checks']==1
(E/'injected_veto.json').write_text(json.dumps(subset,indent=2)+'\n')
if len(sys.argv)>2:
    tests=[json.loads(Path(x).read_text().splitlines()[0])for x in sys.argv[2:]]
    assert len(tests)==4
    for t in tests:
        print(t['id'],t['ok'],t.get('exception',''))
    (E/'invalid_poses.json').write_text(json.dumps([{k:t.get(k)for k in ('id','ok','exception')}for t in tests],indent=2)+'\n')
