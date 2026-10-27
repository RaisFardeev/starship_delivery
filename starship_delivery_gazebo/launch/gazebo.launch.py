import os
from ament_index_python.packages import get_package_share_directory
from launch.actions import DeclareLaunchArgument
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import IncludeLaunchDescription
from nav2_common.launch import ReplaceString
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    world_path = LaunchConfiguration('world_path')
    bridge_file_path = LaunchConfiguration('bridge_file_path')
    namespace = LaunchConfiguration("namespace")
    declare_bridge_file_path_cmd = DeclareLaunchArgument(
        name='bridge_file_path',
        default_value=os.path.join(get_package_share_directory('starship_delivery_gazebo'), 'config', 'bridge.yaml'),
        description='Bridge configuration'
    )
    namespaced_bridge_file_path = ReplaceString(
        source_file=bridge_file_path,
        replacements={'<robot_namespace>': ('/', namespace)}
    )
    gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        namespace=namespace,
        parameters=[{'config_file': namespaced_bridge_file_path}]
    )
    declare_world_path_cmd = DeclareLaunchArgument(
        name='world_path',
        default_value=os.path.join(get_package_share_directory('starship_delivery_gazebo'), 'worlds', 'empty.world'),
        description='Specify world file'
    )
    gzserver_cmd = IncludeLaunchDescription(
        os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'),
        launch_arguments={'gz_args': ['-r -s -v4 ', world_path],
                          'on_exit_shutdown': 'true'}.items()
    )

    gzclient_cmd = IncludeLaunchDescription(
        os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'),
        launch_arguments={'gz_args': '-g -v4 '}.items()
    )
    ld = LaunchDescription()
    ld.add_action(declare_world_path_cmd)
    ld.add_action(declare_bridge_file_path_cmd)
    ld.add_action(gzserver_cmd)
    ld.add_action(gzclient_cmd)
    ld.add_action(gazebo_ros_bridge_cmd)
    return ld