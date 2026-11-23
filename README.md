# CST8504 Assignment 2: ROS 2 Vision and Motion

**Student Name:** Muhammed Junaid Noor Jawad
**Course:** CST8504 - Applying Artificial Intelligence Techniques

## Overview
This repository contains the ROS 2 packages for Assignment 2. It uses MediaPipe and OpenCV to track hand gestures and control a Turtlesim robot. 

The system captures video from the webcam, detects the index and pinky fingers, and translates those coordinates into movement commands (linear and angular velocity) published to the `cmd_vel` topic.

## Packages
* `aisd_vision`: Captures webcam frames and processes hand landmarks using MediaPipe.
* `aisd_motion`: Subscribes to hand coordinates and publishes `Twist` movement commands.

## Prerequisites
* Ubuntu Server 22.04 (VM or Loaner Laptop)
* ROS 2 Humble
* Python 3

## Setup & Build
1. Install dependencies:
   ```bash
   cd ~/ros2_ws
   rosdep install -i --from-path src --rosdistro humble -y
