from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    params=[{'model_path':ParameterValue(LaunchConfiguration('model_path'),value_type=str)}]
    return LaunchDescription([DeclareLaunchArgument('model_path'),Node(package='onnx_perception',executable='camera.py',output='screen'),Node(package='onnx_perception',executable='inference_node.py',parameters=params,output='screen'),Node(package='onnx_perception',executable='inference_cpp',parameters=params,output='screen')])
