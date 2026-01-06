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
        
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.current_joint_state = None
        self.create_subscription(JointState, '/joint_states', self.joint_state_callback, 10)
        
        self.cli_cartesian = self.create_client(GetCartesianPath, '/compute_cartesian_path')
        
        self.traj_pub = self.create_publisher(
            JointTrajectory, 
            '/manipulator_controller/joint_trajectory', 
            10)

        self.base_frame = 'base_link'
        self.tip_frame = 'tcp' 

        self.get_logger().info('Fanuc Controller Ready! 長按 J1-J6 按鈕以移動，放開即停。')

    def joint_state_callback(self, msg):
        self.current_joint_state = msg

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
        msg.joint_names = self.current_joint_state.name
        
        point = JointTrajectoryPoint()
        # 燭台姿勢 (讓手臂向上)
        point.positions = [0.0] * len(msg.joint_names)
        
        point.time_from_start = rclpy.duration.Duration(seconds=5.0).to_msg()
        msg.points = [point]
        
        self.traj_pub.publish(msg)
        self.get_logger().info("執行回原點...")

    # === [新功能] 開始連續移動 (按下按鈕時觸發) ===
    def start_continuous_jog(self, joint_index, direction):
        """
        joint_index: 0~5
        direction: 1 (正向) 或 -1 (反向)
        原理：發送一個「很遠」的目標 (例如 20 度)，但是給它 3 秒慢慢跑。
        """
        if self.current_joint_state is None:
            return

        # 1. 取得當前位置
        target_positions = list(self.current_joint_state.position)
        
        # 2. 設定一個比較遠的目標 (例如 0.5 rad 約 28 度)
        # 這樣當你按住的時候，手臂有足夠的路程可以跑
        far_target = 0.5 * direction 
        if joint_index < len(target_positions):
            target_positions[joint_index] += far_target

        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.current_joint_state.name
        
        point = JointTrajectoryPoint()
        point.positions = target_positions
        
        # 3. 設定速度 (關鍵！)
        # 給它 3.0 秒跑這 28 度，這樣速度適中，不會太快
        point.time_from_start = rclpy.duration.Duration(seconds=6.0).to_msg()
        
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
        root.title("FANUC 安全控制台 (長按移動)")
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

        # --- 底部：關節控制 (長按模式) ---
        tk.Label(root, text="----------------------------------").pack()
        tk.Label(root, text="關節微調 (Joint Jog) - 長按移動，放開即停", font=("Arial", 11, "bold"), fg="red").pack()
        
        f_joints = tk.Frame(root)
        f_joints.pack(pady=10)
        
        # 建立 J1 ~ J6 的控制按鈕
        for i in range(6):
            row_f = tk.Frame(f_joints)
            row_f.pack(pady=2)
            tk.Label(row_f, text=f"J{i+1}: ", width=4).pack(side=tk.LEFT)
            
            # === 這裡就是修改 UI 的關鍵 ===
            
            # 建立 [減號] 按鈕 (不使用 command)
            btn_minus = tk.Button(row_f, text="<<<", width=6, bg="lightgray")
            btn_minus.pack(side=tk.LEFT, padx=5)
            # 綁定：按下滑鼠 -> 開始移動 (-1方向)
            btn_minus.bind('<ButtonPress-1>', lambda event, idx=i: self.node.start_continuous_jog(idx, -1))
            # 綁定：放開滑鼠 -> 停止
            btn_minus.bind('<ButtonRelease-1>', lambda event: self.node.stop_robot())

            # 建立 [加號] 按鈕
            btn_plus = tk.Button(row_f, text=">>>", width=6, bg="lightgray")
            btn_plus.pack(side=tk.LEFT, padx=5)
            # 綁定：按下滑鼠 -> 開始移動 (+1方向)
            btn_plus.bind('<ButtonPress-1>', lambda event, idx=i: self.node.start_continuous_jog(idx, 1))
            # 綁定：放開滑鼠 -> 停止
            btn_plus.bind('<ButtonRelease-1>', lambda event: self.node.stop_robot())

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