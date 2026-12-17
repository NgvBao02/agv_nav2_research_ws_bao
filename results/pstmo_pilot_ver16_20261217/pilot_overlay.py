"""Build an isolated test overlay containing the same selectors as the native replay."""
from pathlib import Path
import sys,shutil,subprocess,os,hashlib,json
S=Path(__file__).resolve().parent
R=S.parents[3]
T=Path(sys.argv[1]).resolve()
T.mkdir(parents=True,exist_ok=False)
A='adaptive_pivot_g2'
for pkg in (A,A+'_nav2',A+'_benchmark'):
    source=Path(sys.argv[2]) if len(sys.argv)>2 and pkg.endswith('benchmark') else R/'src'/pkg
    shutil.copytree(source,T/pkg,ignore=shutil.ignore_patterns('*.pyc','__pycache__','.pytest_cache'))
p=T/(A+'_nav2')/'src/adaptive_pivot_g2_smoother.cpp'
s=p.read_text()
start=s.index('  path_optimization = adaptive_pivot_g2::optimize_corner_states(')
end=s.index('  if (!path_optimization.valid)',start)
s=s[:start]+'''  std::vector<bool> pass;
  for (const auto & c : decisions) {pass.push_back(c.pass_through);}
  const char * selector = std::getenv("PSTMO_V16_SELECTOR");
  const std::string policy = selector ? selector : "dp";
  if (policy != "dp" && policy != "greedy" && policy != "equal") {
    throw nav2_core::FailedToSmoothPath("unexpected pilot policy");
  }
  path_optimization = choose(
    corner_states, shared_segment_lengths, segment_margins, pass, policy);
  std::string trace;
  for (auto j : path_optimization.selected_state_indices) {trace += std::to_string(j);}
  RCLCPP_INFO(logger_, "PILOT16 policy=%s states=%s", policy.c_str(), trace.c_str());
'''+s[end:]
sel=(S/'replay.cpp').read_text().split('using Graph = ')[1]
sel='using Graph = '+sel.replace('const std::vector<bool> & pass)','const std::vector<bool> & pass, const std::string & policy)')
p.write_text('#include <cstdlib>\n#include <cmath>\n#include "adaptive_pivot_g2_nav2/adaptive_pivot_g2_smoother.hpp"\n'+sel+s)
files={str(f.relative_to(T)):hashlib.sha256(f.read_bytes()).hexdigest() for f in T.glob('**/*') if f.is_file()}
(T/'sources.json').write_text(json.dumps(files,indent=2)+'\n')
subprocess.run(['colcon','build','--executor','sequential','--base-paths',A,A+'_nav2',A+'_benchmark'],cwd=T,
               env=dict(os.environ,MAKEFLAGS='-j2',CMAKE_BUILD_PARALLEL_LEVEL='2'),check=True)
