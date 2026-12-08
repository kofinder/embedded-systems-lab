#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
class Camera(Node):
 def __init__(self):
  super().__init__('synthetic_camera'); self.pub=self.create_publisher(Image,'/camera/image_raw',qos_profile_sensor_data); self.timer=self.create_timer(.2,self.tick); self.i=0
 def tick(self):
  m=Image(); m.header.stamp=self.get_clock().now().to_msg(); m.header.frame_id='camera_optical_frame'; m.height=m.width=32; m.encoding='bgr8'; m.step=96; m.data=bytes([0,self.i%256,255])*1024; self.i+=16; self.pub.publish(m)
def main():
 rclpy.init(); n=Camera()
 try:rclpy.spin(n)
 finally:n.destroy_node();rclpy.try_shutdown()
if __name__=='__main__':main()
