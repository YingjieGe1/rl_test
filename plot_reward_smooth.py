import os
import pandas as pd
import matplotlib.pyplot as plt
import re

# 设置 reward 文件夹路径
log_dir = "ppo_logs"

# 获取所有 manual_*.csv 文件
reward_files = [f for f in os.listdir(log_dir) if f.startswith("monitor_") and f.endswith(".csv")]

# 提取时间戳用于排序（格式：manual_20250731_110619.csv）
def extract_timestamp(filename):
    match = re.search(r"monitor_(\d{8})_(\d{6})", filename)
    if match:
        return int(match.group(1) + match.group(2))  # → 20250731110619
    return float("inf")

# 按时间排序
reward_files.sort(key=extract_timestamp)

# 合并 reward（跳过每个文件的第一个 episode）
rewards = []
for file in reward_files:
    full_path = os.path.join(log_dir, file)
    try:
        if file.startswith("monitor_"):
            df = pd.read_csv(full_path, skiprows=1)  # SB3 monitor 格式
            rewards.extend(df["r"].tolist()[1:])  # 跳过第一个 episode
        else:
            df = pd.read_csv(full_path)
            rewards.extend(df["reward"].tolist()[2:])  # 跳过第一个 episode
    except Exception as e:
        print(f"❌ 错误读取 {file}: {e}")

# 生成 episode 序列
episodes = list(range(len(rewards)))

# ✅ 计算滑动平均
def moving_average(data, window_size=10):
    return pd.Series(data).rolling(window=window_size, min_periods=1).mean().tolist()

smoothed_rewards = moving_average(rewards, window_size=50)

# 绘图
plt.figure(figsize=(12, 6))
plt.plot(episodes, smoothed_rewards, label="Smoothed Reward", color='darkgreen')
plt.xlabel("Episode")
plt.ylabel("Total Reward")
plt.title("Smoothed Episode Reward Curve")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
