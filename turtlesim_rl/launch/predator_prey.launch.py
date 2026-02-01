#!/usr/bin/env python3
"""Launch turtlesim + predator-prey env (no obstacles)."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("num_predators", default_value="2", description="Number of predators"),
        DeclareLaunchArgument("num_prey", default_value="3", description="Number of prey"),
        Node(
            package="turtlesim",
            executable="turtlesim_node",
            name="turtlesim",
            output="screen",
        ),
        Node(
            package="turtlesim_rl",
            executable="env_node",
            name="predator_prey_env",
            output="screen",
            parameters=[
                {
                    "num_predators": LaunchConfiguration("num_predators"),
                    "num_prey": LaunchConfiguration("num_prey"),
                }
            ],
        ),
    ])
