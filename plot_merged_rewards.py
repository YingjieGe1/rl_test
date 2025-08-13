import os
import pandas as pd
import matplotlib.pyplot as plt
import re

# 设置日志文件夹路径
log_dir = "ppo_logs"

# 获取所有以 monitor_ 或 manual_ 开头的 CSV 文件
# reward_files = [f for f in os.listdir(log_dir) if f.startswith("manual_") and f.endswith(".csv")]
reward_files = [f for f in os.listdir(log_dir) if f.startswith("monitor_") and f.endswith(".csv")]
# reward_files = [f for f in os.listdir(log_dir) if (f.startswith("monitor_") or f.startswith("manual_")) and f.endswith(".csv")]

# 按文件名中的时间戳排序（提取 monitor_20250731_110619）
def extract_timestamp(filename):
    match = re.search(r"(?:monitor|manual)_(\d{8}_\d{6})", filename)
    if match:
        # 转换为一个可排序的整数（时间戳格式 yyyymmddHHMMSS）
        return int(match.group(1).replace("_", ""))
    return 0

reward_files.sort(key=extract_timestamp)

# 合并所有 reward 数据（跳过每个文件的第一个 episode）
rewards = []
for file in reward_files:
    full_path = os.path.join(log_dir, file)
    if file.startswith("monitor_"):
        df = pd.read_csv(full_path, skiprows=1)  # SB3 monitor 格式
        rewards.extend(df["r"].tolist()[1:])  # 跳过第一个 episode
    else:
        df = pd.read_csv(full_path)
        rewards.extend(df["reward"].tolist()[2:])  # 跳过第一个 episode

# 生成 episode 序列
episodes = list(range(len(rewards)))

# 绘图
plt.figure(figsize=(12, 6))
plt.plot(episodes, rewards, label="Merged Episode Rewards", color='blue')
plt.xlabel("Episode")
plt.ylabel("Total Reward")
plt.title("Merged Episode Reward Curve (excluding first in each file)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
