import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from tf2_ros import Buffer, TransformListener
from tf2_ros import LookupException, ConnectivityException, ExtrapolationException


class GimbalBaseToEENode(Node):
    def __init__(self):
        super().__init__('gimbal_base2ee')

        self.declare_parameter('base_frame', 'gimbal_base')
        self.declare_parameter('ee_frame', 'gimbal_e.e')
        self.declare_parameter('rate', 50.0)

        self.base_frame = self.get_parameter('base_frame').get_parameter_value().string_value
        self.ee_frame = self.get_parameter('ee_frame').get_parameter_value().string_value
        rate = self.get_parameter('rate').get_parameter_value().double_value

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.pose_pub = self.create_publisher(PoseStamped, '/gimbal_base_to_ee', 10)
        self.timer = self.create_timer(1.0 / rate, self.timer_callback)

        self.get_logger().info(
            f'GimbalBaseToEENode started. base="{self.base_frame}", ee="{self.ee_frame}", rate={rate} Hz'
        )

    def timer_callback(self):
        try:
            transform = self.tf_buffer.lookup_transform(
                self.base_frame,
                self.ee_frame,
                rclpy.time.Time()
            )
        except (LookupException, ConnectivityException, ExtrapolationException) as e:

            self.get_logger().warning(f'Failed to lookup transform: {e}')
            return

        msg = PoseStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.base_frame

        msg.pose.position.x = transform.transform.translation.x
        msg.pose.position.y = transform.transform.translation.y
        msg.pose.position.z = transform.transform.translation.z
        msg.pose.orientation = transform.transform.rotation

        self.pose_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = GimbalBaseToEENode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
