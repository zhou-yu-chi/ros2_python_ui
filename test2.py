import sys
import threading
import math
import tkinter as tk
import numpy as np

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from moveit_msgs.srv import GetCartesianPath
from sensor_msgs.msg import JointState
from moveit_msgs.msg import RobotState
from tf2_ros import Buffer, TransformListener
import tf2_geometry_msgs 

# --- 數學工具 ---
def euler_to_quaternion(roll, pitch, yaw):
    qx = np.sin(roll/2) * np.cos(pitch/2) * np.cos(yaw/2) - np.cos(roll/2) * np.sin(pitch/2) * np.sin(yaw/2)
    qy = np.cos(roll/2) * np.sin(pitch/2) * np.cos(yaw/2) + np.sin(roll/2) * np.cos(pitch/2) * np.sin(yaw/2)
    qz = np.cos(roll/2) * np.cos(pitch/2) * np.sin(yaw/2) - np.sin(roll/2) * np.sin(pitch/2) * np.cos(yaw/2)
    qw = np.cos(roll/2) * np.cos(pitch/2) * np.cos(yaw/2) + np.sin(roll/2) * np.sin(pitch/2) * np.sin(yaw/2)
    return [qx, qy, qz, qw]

def quaternion_to_euler(x, y, z, w):
    t0 = +2.0 * (w * x + y * z)
    t1 = +1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(t0, t1)
    t2 = +2.0 * (w * y - z * x)
    t2 = +1.0 if t2 > +1.0 else t2
    t2 = -1.0 if t2 < -1.0 else t2
    pitch = math.asin(t2)
    t3 = +2.0 * (w * z + x * y)
    t4 = +1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(t3, t4)
    return roll, pitch, yaw

class FanucWorldController(Node):
    def __init__(self):
        super().__init__('fanuc_world_ui')
        # [耳朵 1] TF 監聽器：負責聽座標位置
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # [耳朵 2] 訂閱者 (Subscriber)：負責聽現在關節幾度
        self.current_joint_state = None
        self.create_subscription(JointState, '/joint_states', self.joint_state_callback, 10)
        # [嘴巴 1] 服務客戶端 (Client)：負責打電話給 MoveIt 請求算路徑
        self.cli_cartesian = self.create_client(GetCartesianPath, '/compute_cartesian_path')
        
        # [嘴巴 2] 發布者 (Publisher)：負責對控制器發號施令
        self.traj_pub = self.create_publisher(
            JointTrajectory, 
            '/manipulator_controller/joint_trajectory', 
            10)

        self.base_frame = 'base_link'
        self.tip_frame = 'tcp' 

        self.get_logger().info('Fanuc Controller Ready! 請先使用 [回原點] 或 [關節微調] 解開姿勢')
    #聽覺處理
    def joint_state_callback(self, msg):
        #每當手臂送出新的關節角度（每秒可能幾十次），這個函式就會被觸發，把最新的角度存到變數裡，讓我們隨時知道手臂在哪。
        self.current_joint_state = msg
    #數學補強
    #MoveIt 算出的路徑有時候沒有時間標記，這個函式人工幫每個路徑點加上時間戳記（Timestamp），告訴控制器「要在幾秒的時候走到這個點」，讓動作變平滑。
    def retime_trajectory(self, trajectory, avg_speed=0.25):
        new_traj = trajectory
        current_time = 0.0
        for i in range(len(new_traj.points)):
            if i == 0:
                new_traj.points[i].time_from_start = rclpy.duration.Duration(seconds=0.0).to_msg()
                continue
            prev_pos = np.array(new_traj.points[i-1].positions)
            curr_pos = np.array(new_traj.points[i].positions)
            max_joint_dist = np.max(np.abs(curr_pos - prev_pos))
            dt = max_joint_dist / avg_speed
            if dt < 0.05: dt = 0.05
            current_time += dt
            seconds = int(current_time)
            nanoseconds = int((current_time - seconds) * 1e9)
            new_traj.points[i].time_from_start.sec = seconds
            new_traj.points[i].time_from_start.nanosec = nanoseconds
            new_traj.points[i].velocities = []
            new_traj.points[i].accelerations = []
        return new_traj

    # === [功能 1] 強制回原點 ===
    def move_to_home(self):
        if self.current_joint_state is None:
            self.get_logger().warn("未收到關節數據")
            return

        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.current_joint_state.name # 自動抓名字
        
        point = JointTrajectoryPoint()
        # 設定一個安全的 Candle Pose (垂直向上)
        # 假設 6 軸，J5=-1.57(轉90度) 通常是讓手腕垂直
        point.positions = [0.0] * len(msg.joint_names)
        
        # 嘗試讓第 5 軸轉 0 度 (水平) 或 -1.57 (垂直)，這裡先全 0
        # 如果全 0 是躺平，你可以試著改某個軸
        point.positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0] 

        point.time_from_start = rclpy.duration.Duration(seconds=5.0).to_msg()
        msg.points = [point]
        
        self.traj_pub.publish(msg)
        self.get_logger().info("執行回原點...")

    # === [功能 2] 單軸關節微調 (Jog) ===
    def jog_joint(self, joint_index, value):
        """
        手動調整第 joint_index 個關節 (0~5)
        value: 增加或減少的角度 (弧度)
        不經過 MoveIt 計算。這是最底層、最直接的控制。
        """
        if self.current_joint_state is None:
            return

        # 取得當前角度
        current_positions = list(self.current_joint_state.position)
        # 確保順序正確 (有些驅動 joint_state 順序會亂跳，但暫時假設它是對的)
        # 更好的做法是 map name to position，這裡簡化處理
        
        if joint_index >= len(current_positions):
            return

        target_positions = current_positions[:]
        target_positions[joint_index] += value

        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.current_joint_state.name
        
        point = JointTrajectoryPoint()
        point.positions = target_positions
        point.time_from_start = rclpy.duration.Duration(seconds=0.5).to_msg() # 0.5秒反應
        
        msg.points = [point]
        self.traj_pub.publish(msg)
        self.get_logger().info(f"關節 J{joint_index+1} 移動 {value}")

    # === [新功能] 開始連續移動 (按下按鈕時觸發) ===
    def start_continuous_jog(self, joint_index, direction):
        """
        joint_index: 0~5
        direction: 1 (正向) 或 -1 (反向)
        原理：發送一個「很遠」的目標，讓它慢慢動，直到收到停止指令。
        """
        if self.current_joint_state is None:
            return

        # 1. 計算一個「很遠」的目標 (例如轉 20 度 = 0.35 rad)
        # 這樣使用者按住時，手臂有足夠的空間可以一直跑
        target_positions = list(self.current_joint_state.position)
        far_target = 0.35 * direction # 0.35弧度 約 20度
        target_positions[joint_index] += far_target

        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.current_joint_state.name
        
        point = JointTrajectoryPoint()
        point.positions = target_positions
        
        # 2. 設定速度 (關鍵！)
        # 給它 3 秒鐘跑這 20 度 -> 速度約 6度/秒 (這是一個很安全的速度)
        # 如果嫌太慢，把 seconds 改小 (例如 1.5)
        point.time_from_start = rclpy.duration.Duration(seconds=3.0).to_msg()
        
        msg.points = [point]
        self.traj_pub.publish(msg)
        self.get_logger().info(f"J{joint_index+1} 開始移動...")

    # === [新功能] 強制停止 (放開按鈕時觸發) ===
    def stop_robot(self):
        """
        原理：讀取「當下瞬間」的位置，命令手臂 0.1秒內停在這裡。
        這會覆蓋掉原本還沒跑完的軌跡。
        """
        if self.current_joint_state is None:
            return

        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.current_joint_state.name
        
        point = JointTrajectoryPoint()
        # 停在「當前位置」
        point.positions = list(self.current_joint_state.position)
        # 極短時間完成 (0.1秒)，達到急煞效果
        point.time_from_start = rclpy.duration.Duration(seconds=0.1).to_msg()
        
        msg.points = [point]
        self.traj_pub.publish(msg)
        self.get_logger().info("🛑 停止移動")

    # === [功能 3] XYZ 直線移動 ===
    def move_robot(self, axis, value, mode='linear'):
        try:
            if not self.tf_buffer.can_transform(self.base_frame, self.tip_frame, rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=1.0)):
                return
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.tip_frame, rclpy.time.Time())
        except Exception:
            return

        target_pose = Pose()
        target_pose.position.x = trans.transform.translation.x
        target_pose.position.y = trans.transform.translation.y
        target_pose.position.z = trans.transform.translation.z
        cur_q = trans.transform.rotation
        
        if mode == 'linear':
            if axis == 'x': target_pose.position.x += value
            elif axis == 'y': target_pose.position.y += value
            elif axis == 'z': target_pose.position.z += value
            target_pose.orientation = cur_q
        elif mode == 'angular':
             cur_r, cur_p, cur_y = quaternion_to_euler(cur_q.x, cur_q.y, cur_q.z, cur_q.w)
             if axis == 'r': cur_r += value
             elif axis == 'p': cur_p += value
             elif axis == 'y': cur_y += value
             new_q = euler_to_quaternion(cur_r, cur_p, cur_y)
             target_pose.orientation.x = new_q[0]
             target_pose.orientation.y = new_q[1]
             target_pose.orientation.z = new_q[2]
             target_pose.orientation.w = new_q[3]

        self.get_logger().info(f"計算 XYZ 路徑: {axis} {value}")

        if not self.cli_cartesian.wait_for_service(timeout_sec=1.0): return

        req = GetCartesianPath.Request()
        req.header.frame_id = self.base_frame
        req.header.stamp = self.get_clock().now().to_msg()
        req.group_name = 'manipulator'
        
        if self.current_joint_state is None: return
        req.start_state = RobotState()
        req.start_state.joint_state = self.current_joint_state
        req.waypoints = [target_pose]
        req.max_step = 0.005 
        req.jump_threshold = 0.0 
        req.avoid_collisions = True 

        future = self.cli_cartesian.call_async(req)
        future.add_done_callback(self.execute_callback)

    def execute_callback(self, future):
        try:
            response = future.result()
            if response.fraction < 0.8 or len(response.solution.joint_trajectory.points) < 2:
                self.get_logger().warn(f"直線規劃失敗 (完成度 {response.fraction*100:.1f}%)。請改用[關節微調]移動手臂！")
                return
            
            traj = response.solution.joint_trajectory
            traj = self.retime_trajectory(traj, avg_speed=0.25)
            traj.header.frame_id = self.base_frame 
            traj.header.stamp = self.get_clock().now().to_msg()

            self.traj_pub.publish(traj)
            self.get_logger().info(f"發送直線軌跡")
        except Exception as e:
            self.get_logger().error(f"Error: {e}")

class App:
    def __init__(self, root, node):
        self.node = node
        root.title("FANUC 控制台 - 線性 + 關節")
        root.geometry("600x500")

        # --- 頂部：回原點 ---
        tk.Button(root, text="緊急回原點 (RESET)", command=self.node.move_to_home, bg="red", fg="white", font=("Arial", 12, "bold")).pack(pady=10)

        # --- 中間：XYZ 控制 ---
        tk.Label(root, text="XYZ 線性控制 (直角坐標)", font=("Arial", 11, "bold")).pack()
        f_xyz = tk.Frame(root)
        f_xyz.pack(pady=5)
        step = 0.05
        self.create_btn(f_xyz, "X+", lambda: self.node.move_robot('x', step), "lightblue")
        self.create_btn(f_xyz, "X-", lambda: self.node.move_robot('x', -step), "lightblue")
        self.create_btn(f_xyz, "Y+", lambda: self.node.move_robot('y', step), "lightgreen")
        self.create_btn(f_xyz, "Y-", lambda: self.node.move_robot('y', -step), "lightgreen")
        self.create_btn(f_xyz, "Z+", lambda: self.node.move_robot('z', step), "pink")
        self.create_btn(f_xyz, "Z-", lambda: self.node.move_robot('z', -step), "pink")

        # --- 底部：關節控制 (解卡死專用) ---
        tk.Label(root, text="----------------------------------").pack()
        tk.Label(root, text="關節微調 (Joint Jog) - 卡死時用這個！", font=("Arial", 11, "bold"), fg="darkblue").pack()
        
        f_joints = tk.Frame(root)
        f_joints.pack(pady=10)
        
        # 建立 J1 ~ J6 的控制按鈕
        joint_step = 0.1 # 每次轉約 5.7 度
        for i in range(6):
            row_f = tk.Frame(f_joints)
            row_f.pack()
            tk.Label(row_f, text=f"J{i+1}: ", width=4).pack(side=tk.LEFT)
            tk.Button(row_f, text="-", width=5, command=lambda idx=i: self.node.jog_joint(idx, -joint_step)).pack(side=tk.LEFT)
            tk.Button(row_f, text="+", width=5, command=lambda idx=i: self.node.jog_joint(idx, joint_step)).pack(side=tk.LEFT)

    def create_btn(self, parent, text, cmd, color):
        tk.Button(parent, text=text, command=cmd, bg=color, width=8, height=2).pack(side=tk.LEFT, padx=5)

def main():
    rclpy.init()
    node = FanucWorldController()
    t = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    t.start()
    root = tk.Tk()
    App(root, node)
    root.mainloop()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()