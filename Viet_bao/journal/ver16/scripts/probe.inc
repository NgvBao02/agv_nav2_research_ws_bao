  std::vector<bool> pass;
  json states=json::array();
  for (auto & c: decisions) {
    pass.push_back(c.pass_through);
    json row=json::array();
    for (auto & s:c.optimization_states) {
      json item={{"d",s.trim_distance},{"cost",s.local_cost},{"pivot",s.pivot&&!c.pass_through}};
      if (!s.pivot) {
        auto & v=c.transition_states[s.payload_index];
        item["peak"]=v.peak_cost;
        item["omega"]=v.max_abs_angular_speed;
        item["E"]=v.candidate.curvature_energy;
        item["T"]=v.common_window_time;
        item["alpha"]=v.candidate.control_fraction;
      }
      row.push_back(item);
    }
    states.push_back(row);
  }
  report["states"]=states;
  report["L"]=shared_segment_lengths;
  report["margin"]=segment_margins;
  report["rejects"]=rejection_counts;
  auto before=std::chrono::steady_clock::now();
  for(int round=0;round<500;round++) {
    path_optimization=choose(corner_states,shared_segment_lengths,segment_margins,pass);
  }
  report["selector_us"]=std::chrono::duration<double,std::micro>(
    std::chrono::steady_clock::now()-before).count()/500;
  report["choice"]=path_optimization.selected_state_indices;
  report["J"]=path_optimization.total_cost;
