"""Passive capture for static offline replay, during a new simulation only."""
import json
import time
from math import dist
from pathlib import Path
import rclpy
from nav2_msgs.msg import Costmap
from geometry_msgs.msg import PolygonStamped
from rclpy.qos import QoSProfile, DurabilityPolicy

rclpy.init()
node = rclpy.create_node('ver16_passive_map_reader')
out = {}
def save(m):
    if 240 == m.metadata.size_x and 160 == m.metadata.size_y:
        out['cells'] = list(m.data)
        out['resolution'] = m.metadata.resolution
        out['origin'] = [m.metadata.origin.position.x, m.metadata.origin.position.y]
        out['stamp'] = m.header.stamp.sec
def poly(m):
    pts = [(p.x,p.y) for p in m.polygon.points]
    if len(pts)==4:
        out['sides'] = [dist(pts[j-1],p) for j,p in enumerate(pts)]
node.create_subscription(Costmap,'/global_costmap/costmap_raw',save,QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL))
node.create_subscription(PolygonStamped,'/global_costmap/published_footprint',poly,1)
end = time.time()+180
while time.time()<end and not ('sides' in out and 'cells' in out and max(out['cells'])>=254):
    rclpy.spin_once(node,timeout_sec=.5)
assert 'cells' in out and 'sides' in out
with Path('costmap.json').open('x') as f:
    json.dump(out,f)
print({k:v for k,v in out.items() if k!='cells'})
node.destroy_node()
rclpy.shutdown()
