from zebra_crossing_env import ZebraCrossingEnv
from scipy.spatial.transform import Rotation as R
from gazebo_msgs.msg import EntityState
from gazebo_msgs.srv import SetEntityState
import time
import cv2

def stand_and_capture_image_at_fixed_pose(save_path="zebra_snapshot.jpg"):
    # 初始化环境（包含 ROS 节点和图像订阅器）
    env = ZebraCrossingEnv()

    try:
        # 计算 yaw=90° 对应的四元数
        yaw_deg = 90.0
        quat = R.from_euler('z', yaw_deg, degrees=True).as_quat()

        # 设置目标位置和朝向
        target_state = EntityState()
        target_state.name = 'GO1'
        target_state.pose.position.x = 0.0
        target_state.pose.position.y = -2.0
        target_state.pose.position.z = 0.2645
        target_state.pose.orientation.x = quat[0]
        target_state.pose.orientation.y = quat[1]
        target_state.pose.orientation.z = quat[2]
        target_state.pose.orientation.w = quat[3]

        # 等待服务并发送
        while not env.reset_client.wait_for_service(timeout_sec=0.1):
            env.node.get_logger().warn("等待 /demo/set_entity_state 服务...")
            time.sleep(0.1)
        req = SetEntityState.Request()
        req.state = target_state
        future = env.reset_client.call_async(req)
        while not future.done():
            time.sleep(0.1)

        time.sleep(1.0)

        # 进入站立模式
        env.stand_still()
        time.sleep(2.0)

        # 获取并保存图像
        img = env._get_image()
        cv2.imwrite(save_path, img)
        print(f"✅ 图像保存至: {save_path}")

    finally:
        env.close()
        print("🛑 控制结束，环境关闭。")

if __name__ == "__main__":
    stand_and_capture_image_at_fixed_pose("zebra_snapshot.jpg")
