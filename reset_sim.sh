#!/bin/bash

echo "📺 当前 DISPLAY: $DISPLAY"

echo "🛑 Killing all Gazebo & ROS2 related processes..."
killall -9 gzserver gzclient ros2 junior_ctrl > /dev/null 2>&1
pkill -f rviz2

sleep 5

echo "🧹 Cleaning Gazebo model cache and logs..."
rm -rf ~/.gazebo/log/*
rm -f ~/.gazebo/prefs

echo "🧽 Cleaning /dev/shm and /tmp shared memory..."
rm -f /dev/shm/gazebo* /dev/shm/ros* /dev/shm/gz*
rm -rf /tmp/gazebo* /tmp/ros* /tmp/gz*

echo "✅ Done. Gazebo and ROS environment cleaned."

sleep 2

# === 随机选择光照 preset ===
PRESET_DIR="$HOME/go1_ws/src/go1_rl_env_test/light_presets"
mapfile -t PRESETS < <(find "$PRESET_DIR" -name '*.xml' | sort)
NUM_PRESETS=${#PRESETS[@]}
RANDOM_INDEX=$((RANDOM % NUM_PRESETS))
CHOSEN_LIGHT="${PRESETS[$RANDOM_INDEX]}"
echo "🌞 使用光照 preset: $CHOSEN_LIGHT"
echo "[`date`] reset_sim.sh 被执行了！使用光照: $CHOSEN_LIGHT" >> ~/gazebo_light_log.txt

# === 替换 world 文件中的 <light name='sun'> 区块 ===
WORLD_PATH="$HOME/go1_ws/src/unitree_ros2_sim/go1_sim/go1_gazebo/worlds/test.world"

if [ -f "$WORLD_PATH" ]; then
  echo "🧼 正在原地替换光照..."

  awk -v new_light_file="$CHOSEN_LIGHT" '
  BEGIN {
    inside = 0
    insert = ""
    while ((getline line < new_light_file) > 0) {
      insert = insert line "\n"
    }
    close(new_light_file)
  }
  {
    if ($0 ~ /<light[^>]*name=["'"'"']sun["'"'"']/) {
      inside = 1
      printf "%s", insert
      next
    }
    if (inside && $0 ~ /<\/light>/) {
      inside = 0
      next
    }
    if (inside == 0)
      print
  }
  ' "$WORLD_PATH" > "${WORLD_PATH}.tmp" && mv "${WORLD_PATH}.tmp" "$WORLD_PATH"

  echo "✅ 已原地注入光照: $CHOSEN_LIGHT"
else
  echo "❌ 找不到 world 文件：$WORLD_PATH"
fi

echo "🧠 Sourcing ROS2 and workspace setup..."
source /opt/ros/humble/setup.bash
source ~/go1_ws/install/setup.bash

# 🚀 启动 Gazebo 仿真环境
gnome-terminal -- ros2 launch go1_gazebo spawn_go1.launch.py world_file_name:=test.world