int main(int argc, char ** argv) {
  rclcpp::init(argc,argv);
  auto node=std::make_shared<rclcpp_lifecycle::LifecycleNode>("smoother_server");
  adaptive_pivot_g2_nav2::AdaptivePivotG2Smoother plugin;
  plugin.configure(node,"pstmo",nullptr,nullptr,nullptr);
  json map, inputs;
  std::ifstream(argv[1]) >> map;
  std::ifstream(argv[2]) >> inputs;
  grid16=std::make_shared<nav2_costmap_2d::Costmap2D>(240,160,map.at("resolution").get<double>(),-6.,-4.);
  auto data=map.at("cells").get<std::vector<unsigned char>>();
  if(data.size()!=38400) return 3;
  std::copy(data.begin(),data.end(),grid16->getCharMap());
  std::ofstream out(argv[3]);
  for(auto & test:inputs) {
    for(std::string mode: {"dp","greedy","equal","nopivot","cheap_pivot","dt0","dt05","dt1","slack0","slack05","noE","noC","noW","nominal"}) {
      report={{"id",test.at("id")},{"mode",mode}};
      policy=(mode=="greedy"||mode=="equal"||mode=="nopivot"||mode=="cheap_pivot")?mode:"dp";
      nav_msgs::msg::Path path;
      for(auto & p:test.at("poses")){
        geometry_msgs::msg::PoseStamped q;
        q.pose.position.x=p[0]; q.pose.position.y=p[1];
        q.pose.orientation.z=sin(.5*p[2].get<double>()); q.pose.orientation.w=cos(.5*p[2].get<double>());
        path.poses.push_back(q);
      }
      if (test.at("id")=="nan") path.poses.at(1).pose.position.x=NAN;
      if (test.at("id")=="quat") path.poses.back().pose.orientation=geometry_msgs::msg::Quaternion{};
      if (test.at("id")=="quat") path.poses.back().pose.orientation.w=0.0;
      try {
        report["ok"]=plugin.smooth(path,rclcpp::Duration::from_seconds(30));
        if(mode=="dp" || mode=="nominal") {
          auto & xy=report["xy"];
          for(auto & p:path.poses) xy.push_back({p.pose.position.x,p.pose.position.y});
        }
      } catch(const std::exception & e) {report["ok"]=false; report["exception"]=e.what();}
      out<<report.dump()<<std::endl;
    }
  }
  plugin.cleanup();
  rclcpp::shutdown();
}
