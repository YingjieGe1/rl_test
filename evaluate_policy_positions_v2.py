from stable_baselines3 import PPO
from zebra_crossing_env import ZebraCrossingEnv
from stable_baselines3.common.vec_env import DummyVecEnv
import time
import csv
import os

# 起始位置：x, y, yaw (单位：度)
positions = [
    (3.0, -2.0, 135.0),
    (1.75, -2.0, 120.0),
    (0.5, -2.0, 90.0),
    (-0.75, -2.0, 60.0),
    (-2.0, -2.0, 45.0),
    (3.0, 2.0, -135.0),
    (1.75, 2.0, -120.0),
    (0.5, 2.0, -90.0),
    (-0.75, 2.0, -60.0),
    (-2.0, 2.0, -45.0),
]


def evaluate_position(env, model, x, y, yaw_deg, num_trials=3):
	success_count = 0
	for i in range(num_trials):
		print(f"\n🚦 ({x:.2f}, {y:.2f}, {yaw_deg:.1f}°) — 测试 {i+1}/{num_trials}")
		try:
			env.envs[0].reset_robot_position_with_offset(x, y, yaw_deg)
			time.sleep(1)
			env.envs[0].stand_still()
			time.sleep(2)
			env.envs[0].set_motion_mode()
			time.sleep(2)

			obs = env.reset() # ✅ 正确获取起始观测图像
			done = False
			step_count = 0
			max_steps = 50

			while not done and step_count < max_steps:
				action, _ = model.predict(obs)
				obs, reward, done, _= env.step(action)
				# 判断是否成功到达目标
				if x < 0.5:
					if env.envs[0].current_x >= 2.25 and abs(env.envs[0].current_y) < 0.2:
						done = True
						print("✅ 成功到达终点")
						success_count += 1
				elif x > 0.5:
					if env.envs[0].current_x <= -1.25 and abs(env.envs[0].current_y) < 0.2:
						done = True
						print("✅ 成功到达终点")
						success_count += 1
				else:
					if (env.envs[0].current_x <= -1.25 or env.envs[0].current_x >= 2.25) and abs(
							env.envs[0].current_y) < 0.2:
						done = True
						print("✅ 成功到达终点")
						success_count += 1

				if done:
					env.envs[0].stand_still()
					time.sleep(2)

				step_count += 1



		except Exception as e:
			print(f"[⚠️ EXCEPTION] 出错: {e}")
			continue
	return success_count

def main():
	env = ZebraCrossingEnv(enable_random_mirror=False)
	env = DummyVecEnv([lambda: env])
	model = PPO.load("final_model_0731", env=env)

	results = []
	output_csv = "evaluation_results.csv"
	# os.makedirs(os.path.dirname(output_csv), exist_ok=True)

	with open(output_csv, mode='w', newline='') as file:
		writer = csv.writer(file)
		writer.writerow(["x", "y", "yaw_deg", "success_count", "success_rate"])

		for i, (x, y, yaw_deg) in enumerate(positions):
			print(f"\n📍 测试点 {i+1}/10: ({x}, {y}, {yaw_deg})")
			success_count = evaluate_position(env, model, x, y, yaw_deg)
			success_rate = success_count / 3
			writer.writerow([x, y, yaw_deg, success_count, f"{success_rate:.2f}"])
			results.append((x, y, yaw_deg, success_rate))

	print("\n📊 测试完成：")
	total_trials = 0
	total_success = 0
	for x, y, yaw, rate in results:
		trials = 3
		successes = int(rate * trials)
		total_trials += trials
		total_success += successes
		print(f"({x}, {y}, {yaw}°): 成功率 = {rate:.2f} ({successes}/{trials})")

	overall_success_rate = total_success / total_trials
	print(f"\n🎯 总体成功率：{total_success}/{total_trials} = {overall_success_rate:.2%}")

	env.close()

if __name__ == "__main__":
	main()
