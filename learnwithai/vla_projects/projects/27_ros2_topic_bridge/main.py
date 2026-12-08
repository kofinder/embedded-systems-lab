import argparse,json
from vla_course.control import validate,Command
parser=argparse.ArgumentParser();parser.add_argument('--ros',action='store_true',help='actually publish to ROS 2')
args=parser.parse_args()
cmd=validate(Command('MOVE',27,33))
payload=json.dumps({'v':1,'type':cmd.type,'x':cmd.x,'y':cmd.y,'units':'camera_pixels'})
if not args.ros:
    print('DRY RUN: publish on /vla/action:',payload)
    print('For ROS 2: source /opt/ros/jazzy/setup.bash; ./run.sh 27 --ros')
else:
    import rclpy
    from std_msgs.msg import String
    rclpy.init();node=rclpy.create_node('vla_action_publisher')
    pub=node.create_publisher(String,'/vla/action',10)
    msg=String();msg.data=payload
    for _ in range(10):
        pub.publish(msg)
        rclpy.spin_once(node,timeout_sec=.1)
    node.get_logger().info('Published 10 action messages: '+payload)
    node.destroy_node();rclpy.shutdown()
