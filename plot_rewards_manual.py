import os
import pandas as pd
import matplotlib.pyplot as plt
import re

log_dir = "ppo_logs"

# 查找 manual_*.csv 文件
reward_files = [f for f in os.listdir(log_dir) if f.startswith("manual_") and f.endswith(".csv")]

# 更健壮的时间戳提取与排序
def extract_timestamp(filename):
    match = re.search(r"manual_(\d{8})_(\d{6})", filename)
    if match:
        date_str = match.group(1)  # 20250731
        time_str = match.group(2)  # 110619
        return int(date_str + time_str)  # → 20250731110619
    return float("inf")  # 无效文件排最后

reward_files.sort(key=extract_timestamp)

# 合并 reward（跳过每个文件的第一条）
rewards = []
for file in reward_files:
    full_path = os.path.join(log_dir, file)
    try:
        df = pd.read_csv(full_path)
        rewards.extend(df["reward"].tolist()[3:])  # 跳过第一个 episode
    except Exception as e:
        print(f"❌ 读取失败: {file} - {e}")

# 绘图
episodes = list(range(len(rewards)))
plt.figure(figsize=(12, 6))
plt.plot(episodes, rewards, label="Manual Logged Rewards", color='darkorange')
plt.xlabel("Episode")
plt.ylabel("Total Reward")
plt.title("Sorted Manual Episode Reward Curve (excluding first of each file)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
