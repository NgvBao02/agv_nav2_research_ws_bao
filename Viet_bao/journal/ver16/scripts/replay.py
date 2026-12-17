"""Recompile an instrumented scratch copy. No writes to the installed ROS workspace."""
import csv, json, subprocess as sp, tempfile, sys
from pathlib import Path
S=Path(__file__).resolve().parent
R=S.parents[3]
H=R/'docs/warehouse_cross_aisles_5_routes'
D=R/'results/pstmo_journal_repeatability_20261011'
work=Path(tempfile.mkdtemp(prefix='ver16_'))
print(work,flush=True)
rows=list(csv.DictReader((H/'all_125_trials.csv').open(encoding='utf-8-sig')))
jobs=[]
for r in rows:
    if r['method']!='raw':continue
    j=json.loads((R/r['source']).read_text())
    jobs.append(dict(id=r['route_id']+'_'+r['planner'],poses=j['selected_path_poses']))
(work/'inputs.json').write_text(json.dumps(jobs))
assert len(jobs)==25
if sys.argv[1]=='before':
    sp.run("git archive ef21273 src/adaptive_pivot_g2 src/adaptive_pivot_g2_nav2 | tar -x -C "+str(work),shell=True,cwd=R,check=True)
    root=work
else: root=R
nav=root/'src/adaptive_pivot_g2_nav2'
core=root/'src/adaptive_pivot_g2'
src=(nav/'src/adaptive_pivot_g2_smoother.cpp').read_text()
def patch(start,end,text):
    global src
    a=src.index(start,src.index('bool AdaptivePivotG2Smoother::smooth_pipeline'))
    b=src.index(end,a)
    src=src[:a]+text+src[b:]
patch('  if (!costmap_subscriber_)','  const auto started','  const auto costmap=grid16;\n')
patch('  std::vector<geometry_msgs::msg::Point> footprint;', '  CollisionChecker collision_checker', '''
  auto footprint=fallback_footprint_;
  std::string mode=report["mode"];
  if (mode!="nominal") {
    for(auto & p:footprint){ p.x=std::copysign(0.23,p.x);p.y=std::copysign(0.18,p.y); }
  }
  delta_time_selection_=mode=="dt0"?0.:mode=="dt05"?.5:mode=="dt1"?1.:.15;
  time_competitive_slack_=mode=="slack0"?0.:mode=="slack05"?.5:10.;
  selection_weights_={mode=="noC"?0.:.15,mode=="noW"?0.:.10,mode=="noE"?0.:.75};
''')
patch('  path_optimization = adaptive_pivot_g2::optimize_corner_states(', '  if (!path_optimization.valid)',(S/'probe.inc').read_text())
src=src.replace('    decision.candidate_count = window_feasible_count;', '''
    report["windows"].push_back({common_trim,common_entry_speed,common_exit_speed,fastest_time,
      decision.pivot_time,window_feasible_count,transition_branch_open});
    decision.candidate_count = window_feasible_count;''')
src=src.replace('  return true;\n}\n\n}  // namespace adaptive_pivot_g2_nav2','  report["diag"]=json::parse(last_diagnostics_message_);\n  return true;\n}\n\n}  // namespace adaptive_pivot_g2_nav2')
assert 'report["diag"]' in src
# Test an explicit synthetic veto on one sequence, after all native checks.
# Run with "fault" as third argument, never in the nominal data path.
fault=len(sys.argv)>3 and sys.argv[3]=='fault'
if fault:
    src=src.replace('  selected_stitch_rejection = resolve_stitch_rejection(',"""
  report["checks"]=report.value("checks",0)+1;
  if (report["id"]=="R01_Smac2D" && report["choice"]==json::array({0,0,1,1,1,0})) {
    selected_sweep_valid=false;
    selected_stitch_rejection="injected_test_veto";
  }
  selected_stitch_rejection = resolve_stitch_rejection(""")
    (work/'inputs.json').write_text(json.dumps([j for j in jobs if j['id']=='R01_Smac2D']))

(work/'run.cpp').write_text((S/'replay.cpp').read_text()+'\n'+src[:src.index('PLUGINLIB_EXPORT_CLASS')]+'\n'+(S/'driver.inc').read_text())
cm=(nav/'CMakeLists.txt').read_text().split('add_library(')[0].replace('find_package(adaptive_pivot_g2 REQUIRED)','')
(work/'CMakeLists.txt').write_text(cm+f'''
file(GLOB core "{core}/src/*.cpp")
add_executable(offline run.cpp {nav}/src/footprint_safety.cpp ${{core}})
target_include_directories(offline PRIVATE {nav}/include {core}/include)
target_compile_features(offline PRIVATE cxx_std_17)
target_compile_options(offline PRIVATE -O2)
ament_target_dependencies(offline geometry_msgs nav2_core nav2_costmap_2d nav_msgs pluginlib rclcpp rclcpp_lifecycle std_msgs tf2 tf2_ros)
''')
for cmd in [['cmake','-S','.','-B','build'],['cmake','--build','build','-j2'],
            ['build/offline',S.parent/'evidence/costmap.json','inputs.json',Path(sys.argv[2]).resolve(),'--ros-args','--params-file',R/'src/vacuum_robot_gazebo/config/nav2_params.yaml']]:
    sp.run(cmd,cwd=work,check=True)
if len(sys.argv)>3 and sys.argv[3]=='badpose':
    import copy
    for kind in ['nan','quat']:
        job=copy.deepcopy(next(j for j in jobs if j['id']=='R01_ThetaStar'))
        job['id']=kind
        (work/'inputs.json').write_text(json.dumps([job]))
        cmd[3]=str(Path(sys.argv[2]+'.'+kind).resolve())
        sp.run(cmd,cwd=work,check=True)
