// Offline instrumentation compiled into a disposable copy of the plugin.
#include <fstream>
#include <iostream>
#include <nlohmann/json.hpp>
#include "adaptive_pivot_g2_nav2/adaptive_pivot_g2_smoother.hpp"
using json = nlohmann::json;
static json report;
static std::string policy;
static std::shared_ptr<nav2_costmap_2d::Costmap2D> grid16;
using Graph = std::vector<std::vector<adaptive_pivot_g2::CornerState>>;
using Result = adaptive_pivot_g2::PathOptimizationResult;

static Result choose(const Graph & graph, const std::vector<double> & lengths,
  const std::vector<double> & margins, const std::vector<bool> & pass)
{
  if (policy == "dp") return adaptive_pivot_g2::optimize_corner_states(graph,lengths,margins);
  if (policy == "nopivot" || policy == "cheap_pivot") {
    Graph adjusted = graph;
    for (size_t i=0; i<graph.size(); ++i) {
      if (pass[i]) continue;
      for (auto & v: adjusted[i]) {
        if (v.pivot) v.local_cost = policy=="nopivot" ? INFINITY : 0.5*v.local_cost;
      }
    }
    return adaptive_pivot_g2::optimize_corner_states(adjusted,lengths,margins);
  }
  Result r;
  r.total_cost=0;
  double prev=0;
  for (size_t i=0; i<graph.size(); ++i) {
    double limit=INFINITY;
    if (i) limit=lengths[i-1]-margins[i-1]-prev;
    if (policy=="equal") {
      if (i) limit=std::min(limit,(lengths[i-1]-margins[i-1])/2);
      if (i<lengths.size()) limit=std::min(limit,(lengths[i]-margins[i])/2);
    }
    size_t best=graph[i].size();
    double cost=INFINITY;
    for(size_t j=0;j<graph[i].size();++j) {
      const auto & v=graph[i][j];
      if (v.trim_distance<=limit+1e-12 && v.local_cost<cost) {
        best=j;
        cost=v.local_cost;
      }
    }
    if (!std::isfinite(cost)) return Result{};
    r.total_cost+=cost;
    r.selected_state_indices.push_back(best);
    prev=graph[i][best].trim_distance;
  }
  r.valid=true;
  return r;
}
