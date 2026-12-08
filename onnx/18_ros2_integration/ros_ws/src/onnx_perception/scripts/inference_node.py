#!/usr/bin/env python3
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
import onnxruntime as ort
from pipeline import preprocess,verify
class Inference(Node):
 def __init__(self):
  super().__init__('onnx_python'); path=self.declare_parameter('model_path','').value
  if not path:raise ValueError('model_path required')
  opts=ort.SessionOptions();opts.intra_op_num_threads=1
  self.session=ort.InferenceSession(path,sess_options=opts,providers=['CPUExecutionProvider']);self.pub=self.create_publisher(Float32MultiArray,'/perception/python/rgb_mean',10);self.sub=self.create_subscription(Image,'/camera/image_raw',self.callback,qos_profile_sensor_data)
 def callback(self,m):
  try:
   x=preprocess(m.data,m.height,m.width,m.step,m.encoding);t=time.perf_counter();y=verify(self.session.run(['rgb_mean'],{'image':x})[0]);ms=(time.perf_counter()-t)*1000
   out=Float32MultiArray();out.data=y.flatten().tolist();self.pub.publish(out);self.get_logger().debug(f'inference and validation: {ms:.3f} ms')
  except Exception as e:self.get_logger().error(str(e))
def main():
 rclpy.init();n=None
 try:n=Inference();rclpy.spin(n)
 finally:
  if n is not None:n.destroy_node()
  rclpy.try_shutdown()
if __name__=='__main__':main()
