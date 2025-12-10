#!/usr/bin/env python3
import rclpy
import math
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

class GoToLocationNode(Node):
    def __init__(self):
        super().__init__("go_to_loc_node")

        self.pose_threshold_linear = 0.3
        self.pose_threshold_angular = 0.03

        self.target_x = 0.0
        self.target_y = 11.0

        self.pose_ = Pose()

        self.publisher_ = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.subscriber_ = self.create_subscription(Pose, "/turtle1/pose", self.callback_turtle_pose, 10)

        self.timer_ = self.create_timer(0.02, self.turtle_controller)

    def callback_turtle_pose(self, msg):
        self.pose_ = msg

    def turtle_controller(self):
        msg = Twist()

        dist_x = self.target_x - self.pose_.x
        dist_y = self.target_y - self.pose_.y
        distance = math.sqrt(dist_x ** 2 + dist_y ** 2)

        target_theta = math.atan2(dist_y, dist_x)
        angle_diff = target_theta - self.pose_.theta
        angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))

        if distance <= self.pose_threshold_linear:
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.publisher_.publish(msg)
            self.get_logger().info("Success!")
            return

        if abs(angle_diff) > self.pose_threshold_angular:
            msg.angular.z = angle_diff
        else:
            msg.linear.x = min(distance, 2.0)

        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = GoToLocationNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()
