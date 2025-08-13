import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from gazebo_msgs.srv import SetEntityState
from gazebo_msgs.msg import EntityState
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import time
import threading
import os
import pty
import subprocess
from scipy.spatial.transform import Rotation as R
import numpy as np


class Go1Controller(Node):
	def __init__(self, target_pose):
		super().__init__('go1_stand_then_move')
		self.target_pose = target_pose  # (x, y, z, yaw_deg)

		self.bridge = CvBridge()
		self.image = None
		self.image_lock = threading.Lock()
		self.image_received = threading.Event()
		self.create_subscription(Image, '/go1/rgb/image_raw', self.image_callback, 10)

		self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
		self.reset_client = self.create_client(SetEntityState, '/demo/set_entity_state')

		# 启动 junior_ctrl 控制器
		self.master_fd, slave_fd = pty.openpty()
		self.junior_proc = subprocess.Popen(
			['ros2', 'run', 'unitree_guide2', 'junior_ctrl'],
			stdin=slave_fd, stdout=slave_fd, stderr=slave_fd, close_fds=True
		)
		os.close(slave_fd)
		self.get_logger().info("🦿 junior_ctrl 启动中…")

		time.sleep(3)  # 稍等初始化完成

		# 定时器开始后续流程
		self.first_call = True
		self.timer = self.create_timer(0.05, self.step)

		self.get_logger().info("🚀 节点初始化完成，等待图像与指令执行")

	def send_key(self, char: str):
		os.write(self.master_fd, char.encode())
		time.sleep(0.1)

	def stand_still(self):
		# 发送停止动作
		stop = Twist()
		stop.linear.x = 0.0
		stop.angular.z = 0.0
		self.cmd_pub.publish(stop)
		time.sleep(1)

		self.get_logger().info("📏 进入站立模式")
		self.send_key('2')
		time.sleep(2)

	def move_to_target_pose(self, x, y, z, yaw_deg):
		# 等待 service 可用
		while not self.reset_client.wait_for_service(timeout_sec=1.0):
			self.get_logger().info('等待 /demo/set_entity_state 服务...')

		# 转为四元数
		quat = R.from_euler('z', yaw_deg, degrees=True).as_quat()

		req = SetEntityState.Request()
		req.state = EntityState()
		req.state.name = 'GO1'
		req.state.pose.position.x = x
		req.state.pose.position.y = y
		req.state.pose.position.z = z
		req.state.pose.orientation.x = quat[0]
		req.state.pose.orientation.y = quat[1]
		req.state.pose.orientation.z = quat[2]
		req.state.pose.orientation.w = quat[3]

		# 速度归零
		req.state.twist.linear.x = 0.0
		req.state.twist.linear.y = 0.0
		req.state.twist.linear.z = 0.0
		req.state.twist.angular.x = 0.0
		req.state.twist.angular.y = 0.0
		req.state.twist.angular.z = 0.0

		future = self.reset_client.call_async(req)
		self.get_logger().info("📡 等待服务返回")
		rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)

		if future.result() is not None:
			self.get_logger().info(f"✅ GO1 已移动至: ({x:.2f}, {y:.2f}, {z:.2f}) 角度: {yaw_deg:.1f}°")
		else:
			self.get_logger().error("❌ /demo/set_entity_state 调用失败或超时！")

	def image_callback(self, msg):
		with self.image_lock:
			self.image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
		self.image_received.set()

	def step(self):
		if self.first_call:
			self.first_call = False
			self.stand_still()
			x, y, z, yaw_deg = self.target_pose
			self.move_to_target_pose(x, y, z, yaw_deg)
			self.get_logger().info("🎥 开始图像流展示")

		# 显示图像
		if self.image is not None:
			with self.image_lock:
				img = self.image.copy()
			h = img.shape[0]
			crop_start = int(h * 6 / 11)
			img = img[crop_start:, :, :]

			# 🚀 缩放到 (84, 84)
			img = cv2.resize(img, (84, 84)).astype(np.uint8)
			cv2.imshow("GO1 Camera Stream", img)
			if cv2.waitKey(1) & 0xFF == ord('q'):
				self.get_logger().info("🔚 用户终止程序")
				rclpy.shutdown()
				cv2.destroyAllWindows()


def main():
	rclpy.init()
	# 🟢 自定义目标位置和角度 (x, y, z, yaw_deg)
	target_pose = (-1.25, 0.0, 0.41, 180.0)
	node = Go1Controller(target_pose)
	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		node.destroy_node()
		rclpy.shutdown()
		cv2.destroyAllWindows()


if __name__ == '__main__':
	main()
