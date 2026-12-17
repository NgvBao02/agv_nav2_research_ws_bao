"""Resume only absent jobs. A provisional record requires a prior manual review."""
from pathlib import Path
import sys,runpy,concurrent.futures as futures
script=Path(__file__).with_name('run_pilot.py')
workers=int(sys.argv[3])
start=int(sys.argv[4])
assert workers in range(1,5)
sys.argv=[str(script),sys.argv[1],sys.argv[2],'--end','0']
p=runpy.run_path(str(script))
jobs=p['queue']
todo=[]
for i in range(start,len(jobs)):
    folder=p['folder']/jobs[i]['key']
    if folder.exists():
        assert (folder/'run.json').exists(), str(folder)
    else:todo.append(i)
with futures.ThreadPoolExecutor(workers) as pool:
    list(pool.map(p['run'],todo))
