from tensorboard.backend.event_processing import event_accumulator
import os
import matplotlib.pyplot as plt

log_dir = "ppo_go1_tensorboard"  # 你的 tensorboard 日志主目录
tag = 'rollout/ep_rew_mean'      # 记录 reward 的 tag
all_rewards = []

# 遍历所有 run 文件夹
for subdir in sorted(os.listdir(log_dir)):
    path = os.path.join(log_dir, subdir)
    if not os.path.isdir(path):
        continue
    try:
        ea = event_accumulator.EventAccumulator(path)
        ea.Reload()
        if tag in ea.Tags()['scalars']:
            scalars = ea.Scalars(tag)
            steps = [s.step for s in scalars]
            values = [s.value for s in scalars]
            all_rewards.append((steps, values))
    except Exception as e:
        print(f"❌ 无法处理 {subdir}: {e}")

# 绘图
plt.figure(figsize=(10, 5))
for steps, values in all_rewards:
    plt.plot(steps, values, alpha=0.3)  # 多条曲线

# 平均曲线（可选）
if all_rewards:
    import numpy as np
    all_steps = sorted(set(step for steps, _ in all_rewards for step in steps))
    mean_values = []
    for step in all_steps:
        vals = [v[i] for steps, v in all_rewards if step in steps for i in range(len(steps)) if steps[i] == step]
        mean_values.append(np.mean(vals) if vals else np.nan)
    plt.plot(all_steps, mean_values, label='Mean Reward', color='black')

plt.xlabel("Timesteps")
plt.ylabel("Episode Reward")
plt.title("Training Reward Curve")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
