from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue
import os

def generate_launch_description():
    # Declare arguments
    declared_arguments = [
        DeclareLaunchArgument("use_sim_time", default_value="true", description="Use simulation clock if true"),
    ]

    # Initialize Arguments
    use_sim_time = LaunchConfiguration("use_sim_time")

    # Get robot description
    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]), " ",
        PathJoinSubstitution([FindPackageShare("simple_workcell_description"), "urdf", "simple_workcell.urdf.xacro"]),
    ])
    robot_description = {"robot_description": ParameterValue(robot_description_content, value_type=str)}

    # Get semantic description
    robot_description_semantic_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]), " ",
        PathJoinSubstitution([FindPackageShare("simple_workcell_moveit_config"), "srdf", "simple_ur5e_workcell.srdf"]),
    ])
    robot_description_semantic = {"robot_description_semantic": ParameterValue(robot_description_semantic_content, value_type=str)}
    
    # Get Kinematics parameters
    kinematics_yaml = PathJoinSubstitution([FindPackageShare("simple_workcell_moveit_config"), "config", "kinematics.yaml"])

    # Get OMPL parameters
    ompl_planning_yaml = PathJoinSubstitution([FindPackageShare("simple_workcell_moveit_config"), "config", "ompl_planning.yaml"])

    # Define Planning Pipeline
    planning_pipeline = {
        "move_group": {
            "planning_plugin": "ompl_interface/OMPLPlanner",
            "request_adapters": "default_planner_request_adapters/AddTimeOptimalParameterization default_planner_request_adapters/FixWorkspaceBounds default_planner_request_adapters/FixStartStateBounds default_planner_request_adapters/FixStartStateCollision default_planner_request_adapters/FixStartStatePathConstraints",
            "start_state_max_bounds_error": 0.1,
        }
    }

    # Trajectory Execution
    trajectory_execution = {
        "moveit_manage_controllers": True,
        "trajectory_execution.allowed_execution_duration_scaling": 1.2,
        "trajectory_execution.allowed_goal_duration_margin": 0.5,
        "trajectory_execution.allowed_start_tolerance": 0.01,
    }

    # RViz
    rviz_config_file = PathJoinSubstitution([FindPackageShare("simple_workcell_moveit_config"), "rviz", "moveit.rviz"])

    # Controller YAML file path (NEW)
    moveit_controllers_yaml = PathJoinSubstitution(
        [FindPackageShare("simple_workcell_moveit_config"), "config", "moveit_controllers.yaml"]
    )

    # Nodes
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description, {"use_sim_time": use_sim_time}],
    )
    
    joint_state_publisher = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
    )

    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            robot_description,
            robot_description_semantic,
            kinematics_yaml,
            ompl_planning_yaml,
            planning_pipeline,
            trajectory_execution,
            moveit_controllers_yaml,  # <-- Replaced old 'moveit_controllers' dict with this
            {"use_sim_time": use_sim_time},
        ],
    )
    
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file],
        parameters=[
            robot_description,
            robot_description_semantic,
            ompl_planning_yaml,
            kinematics_yaml,
            {"use_sim_time": use_sim_time},
        ],
    )

    return LaunchDescription(
        declared_arguments + [
            robot_state_publisher,
            joint_state_publisher,
            move_group_node,
            rviz_node,
        ]
    )