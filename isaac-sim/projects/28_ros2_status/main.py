from coursekit.sim_core import IsaacSession
with IsaacSession("28_ros2_status") as sim:
    try:
        import rclpy
        from std_msgs.msg import String
    except ImportError as exc:
        raise RuntimeError("ROS 2 Jazzy must be available to Isaac Sim's Python runtime. See README.") from exc
    rclpy.init()
    node=rclpy.create_node("isaac_course_status")
    pub=node.create_publisher(String,"/isaac_course/status",10)
    try:
        sim.cube("RosDemo",(0,0,0.5),0.4,(0.2,0.7,0.6))
        for i in range(15):
            msg=String(); msg.data=f"Isaac Sim step {i}"
            pub.publish(msg)
            rclpy.spin_once(node,timeout_sec=0.01)
            sim.step(1)
    finally:
        node.destroy_node()
        rclpy.shutdown()
