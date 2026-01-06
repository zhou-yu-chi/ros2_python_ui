import sys
import threading
import math
import yaml
import os
import time
import tkinter as tk
from tkinter import messagebox, filedialog
import numpy as np

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from moveit_msgs.srv import GetCartesianPath
from sensor_msgs.msg import JointState
from moveit_msgs.msg import RobotState
from tf2_ros import Buffer, TransformListener

def quaternion_to_matrix(qx, qy, qz, qw):
    """ 將四元數轉換為 3x3 旋轉矩陣 """
    # 用途：當我們要計算「相對於夾爪前方移動 10 公分」時，必須用矩陣相乘來算出在世界座標該往哪走。
    import numpy as np
    R = np.array([
        [1 - 2*qy**2 - 2*qz**2,  2*qx*qy - 2*qz*qw,      2*qx*qz + 2*qy*qw],
        [2*qx*qy + 2*qz*qw,      1 - 2*qx**2 - 2*qz**2,  2*qy*qz - 2*qx*qw],
        [2*qx*qz - 2*qy*qw,      2*qy*qz + 2*qx*qw,      1 - 2*qx**2 - 2*qy**2]
    ])
    return R

def quaternion_to_euler(x, y, z, w):
    # 將四元數轉成 R/P/Y 角度。
    # 用途：只是為了在介面上顯示給你看，讓人類讀得懂。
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

class FanucMasterNode(Node):
    def __init__(self):
        super().__init__('fanuc_master_control')
        
        self.base_frame = 'base_link'
        self.target_frame = 'tcp'

        # 定義 TF 監聽器。這是為了知道 "tcp" (末端) 相對於 "base_link" (基座) 的位置。
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.current_joints = []
        self.joint_names = []
        self.sub_joints = self.create_subscription(
            #JointState：訊息格式這裡規定要包含角度、速度等資訊。
            #'/joint_states'：頻道名稱 (Topic)。這是 ROS 裡最標準的頻道，所有機器人都會把關節角度丟到這裡。
            #如果數據來得太快處理不完，最多幫你保留最新的 10 筆，舊的就丟掉。
            JointState, '/joint_states', self.joint_callback, 10)

        self.traj_pub = self.create_publisher(
            #'/manipulator_controller/joint_trajectory'：頻道名稱。這是 FANUC 手臂控制器的接收端。您把命令丟進這裡，底層驅動程式收到後就會開始推動馬達。
            JointTrajectory, '/manipulator_controller/joint_trajectory', 10)
        self.cli_cartesian = self.create_client(
            #GetCartesianPath：服務格式 (Service Type)。這定義了請求單（Request: 我要從 A 點走直線到 B 點）和回覆單（Response: 好的，這是一連串的路徑點 / 或者失敗）。
            #'/compute_cartesian_path'：服務名稱。這是 MoveIt 提供計算服務的窗口。
            GetCartesianPath, '/compute_cartesian_path')
        
        self.recorded_waypoints = {}
        self.point_count = 1
        self.is_moving = False

        # --- 新增：使用者座標矩陣 (預設為單位矩陣 = 跟世界一樣) ---
        self.user_frame_matrix = np.eye(3) 
        self.get_logger().info("Fanuc Master Node Started!")

    def joint_callback(self, msg):
        self.current_joints = list(msg.position)
        if not self.joint_names:
            self.joint_names = msg.name

    def get_current_pose_data(self):
        data = {'x': 0.0, 'y': 0.0, 'z': 0.0, 'r': 0.0, 'p': 0.0, 'y': 0.0, 'valid': False}
        try:
            if self.tf_buffer.can_transform(self.base_frame, self.target_frame, rclpy.time.Time()):
                trans = self.tf_buffer.lookup_transform(self.base_frame, self.target_frame, rclpy.time.Time())
                data['x'] = trans.transform.translation.x
                data['y'] = trans.transform.translation.y
                data['z'] = trans.transform.translation.z
                qx = trans.transform.rotation.x
                qy = trans.transform.rotation.y
                qz = trans.transform.rotation.z
                qw = trans.transform.rotation.w
                r, p, y = quaternion_to_euler(qx, qy, qz, qw)
                data['r'], data['p'], data['y'] = r, p, y
                data['valid'] = True
        except Exception:
            pass
        return data
    
    # --- 新增：設定當前姿態為使用者座標 ---
    def set_current_as_user_frame(self):
        try:
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.target_frame, rclpy.time.Time())
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w
            # 將當前的旋轉存起來，當作 User Frame 的基準
            self.user_frame_matrix = quaternion_to_matrix(qx, qy, qz, qw)
            return "✅ 已設定當前角度為 User Frame"
        except Exception as e:
            return f"❌ 設定失敗: {e}"

    def stop_motion(self):
        if not self.current_joints: return
        self.is_moving = False
        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = self.current_joints
        point.time_from_start = rclpy.duration.Duration(seconds=0.1).to_msg()
        msg.points = [point]
        self.traj_pub.publish(msg)

    def jog_joint_step(self, joint_idx, step, speed_factor):
        if not self.current_joints: return
        target_pos = self.current_joints[:]
        target_pos[joint_idx] += step
        duration = 0.5 - (speed_factor * 0.4) 
        if duration < 0.1: duration = 0.1
        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.joint_names
        point = JointTrajectoryPoint()
        point.positions = target_pos
        point.time_from_start = rclpy.duration.Duration(seconds=duration).to_msg()
        msg.points = [point]
        self.traj_pub.publish(msg)

    # === 修改：加入 User Mode 邏輯 ===
    def jog_cartesian_step(self, axis, step, speed_val, mode='base'):
        try:
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.target_frame, rclpy.time.Time())
        except Exception:
            return

        target_pose = Pose()
        target_pose.position.x = trans.transform.translation.x
        target_pose.position.y = trans.transform.translation.y
        target_pose.position.z = trans.transform.translation.z
        target_pose.orientation = trans.transform.rotation

        dx, dy, dz = 0.0, 0.0, 0.0
        if axis == 'x': dx = step
        elif axis == 'y': dy = step
        elif axis == 'z': dz = step

        if mode == 'base':
            # [Base] 直接加
            target_pose.position.x += dx
            target_pose.position.y += dy
            target_pose.position.z += dz
            
        elif mode == 'tool':
            # [Tool] 根據「當下」的夾爪旋轉
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w
            R = quaternion_to_matrix(qx, qy, qz, qw)
            global_move = np.dot(R, np.array([dx, dy, dz]))
            target_pose.position.x += global_move[0]
            target_pose.position.y += global_move[1]
            target_pose.position.z += global_move[2]

        elif mode == 'user':
            # --- 新增：[User] 根據「已儲存」的 User Frame 旋轉 ---
            # 直接使用儲存好的 user_frame_matrix 進行轉換
            global_move = np.dot(self.user_frame_matrix, np.array([dx, dy, dz]))
            
            target_pose.position.x += global_move[0]
            target_pose.position.y += global_move[1]
            target_pose.position.z += global_move[2]

        req = GetCartesianPath.Request()
        req.header.frame_id = self.base_frame
        req.header.stamp = self.get_clock().now().to_msg()
        req.group_name = 'manipulator'
        req.start_state = RobotState()
        js = JointState()
        js.name = self.joint_names
        js.position = self.current_joints
        req.start_state.joint_state = js
        req.waypoints = [target_pose]
        req.max_step = 0.01
        req.jump_threshold = 0.0
        req.avoid_collisions = True

        future = self.cli_cartesian.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=0.5)
        
        if future.result() and future.result().fraction > 0.8:
            traj = future.result().solution.joint_trajectory
            real_speed = speed_val * 0.8  
            traj = self.retime_trajectory(traj, avg_speed=real_speed)
            traj.header.frame_id = self.base_frame
            self.traj_pub.publish(traj)

    def retime_trajectory(self, trajectory, avg_speed):
        new_traj = trajectory
        current_time = 0.0
        if avg_speed <= 0.01: avg_speed = 0.01
        for i in range(len(new_traj.points)):
            if i == 0:
                new_traj.points[i].time_from_start = rclpy.duration.Duration(seconds=0.0).to_msg()
                continue
            prev_pos = np.array(new_traj.points[i-1].positions)
            curr_pos = np.array(new_traj.points[i].positions)
            max_dist = np.max(np.abs(curr_pos - prev_pos))
            dt = max_dist / avg_speed
            if dt < 0.02: dt = 0.02
            current_time += dt
            seconds = int(current_time)
            nanoseconds = int((current_time - seconds) * 1e9)
            new_traj.points[i].time_from_start.sec = seconds
            new_traj.points[i].time_from_start.nanosec = nanoseconds
        return new_traj

    def record_point(self):
        if not self.current_joints: return "失敗: 無關節數據"
        pose_data = self.get_current_pose_data()
        xyz_ref = [round(pose_data['x'], 4), round(pose_data['y'], 4), round(pose_data['z'], 4)]
        key = f"p{self.point_count}"
        self.recorded_waypoints[key] = {
            'joints': [round(j, 4) for j in self.current_joints][:6],
            'xyz_ref': xyz_ref,
            'description': f"Point {self.point_count}"
        }
        self.point_count += 1
        return f"✅ 已紀錄 {key}: {xyz_ref}"

    def delete_last_point(self):
        if self.point_count > 1:
            self.point_count -= 1
            key = f"p{self.point_count}"
            if key in self.recorded_waypoints: del self.recorded_waypoints[key]
            return f"🗑️ 已刪除 {key}"
        return "⚠️ 無點可刪"

    def save_yaml(self, filename):
        try:
            with open(filename, 'w') as file:
                yaml.dump(self.recorded_waypoints, file, sort_keys=False)
            return True
        except: return False

class RobotGUI:
    def __init__(self, root, node):
        self.root = root
        self.node = node
        self.root.title("Fanuc 全功能控制台 (Base/Tool/User)")
        self.root.geometry("700x700") # 加高一點
        
        self.jog_thread = None

        # 1. 狀態監控
        frame_status = tk.LabelFrame(root, text="手臂狀態監控", font=("Arial", 12, "bold"))
        frame_status.pack(fill="x", padx=10, pady=5)
        self.lbl_xyz = tk.Label(frame_status, text="XYZ: ...", font=("Consolas", 11), fg="blue")
        self.lbl_xyz.pack(anchor="w", padx=5)
        self.lbl_joints = tk.Label(frame_status, text="Joints: ...", font=("Consolas", 10))
        self.lbl_joints.pack(anchor="w", padx=5)

        # 2. 參數設定區 (Settings)
        frame_settings = tk.LabelFrame(root, text="參數設定", font=("Arial", 12, "bold"))
        frame_settings.pack(fill="x", padx=10, pady=5)

        # --- 修改：座標系選擇 ---
        frame_coord = tk.Frame(frame_settings)
        frame_coord.pack(side=tk.TOP, fill="x", pady=5)
        tk.Label(frame_coord, text="座標系: ", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        self.var_coord_mode = tk.StringVar(value="base") 
        
        tk.Radiobutton(frame_coord, text="🌍 世界 (Base)", variable=self.var_coord_mode, value="base", 
                       bg="lightgray").pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(frame_coord, text="🔧 工具 (Tool)", variable=self.var_coord_mode, value="tool", 
                       bg="lightyellow").pack(side=tk.LEFT, padx=2)
        # 新增 User 選項
        tk.Radiobutton(frame_coord, text="📐 使用者 (User)", variable=self.var_coord_mode, value="user", 
                       bg="lightblue").pack(side=tk.LEFT, padx=2)

        # --- 新增：設定 User Frame 的按鈕 ---
        btn_set_user = tk.Button(frame_coord, text="設定當前角度為 User Frame", 
                                 bg="lightblue", font=("Arial", 8), command=self.cmd_set_user_frame)
        btn_set_user.pack(side=tk.RIGHT, padx=10)

        # 速度與步距
        frame_params = tk.Frame(frame_settings)
        frame_params.pack(side=tk.TOP, fill="x", pady=5)
        tk.Label(frame_params, text="速度:").pack(side=tk.LEFT, padx=5)
        self.scale_speed = tk.Scale(frame_params, from_=0.1, to=1.0, resolution=0.1, orient=tk.HORIZONTAL, length=100)
        self.scale_speed.set(0.3)
        self.scale_speed.pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_params, text="XYZ步距:").pack(side=tk.LEFT)
        self.entry_step_linear = tk.Entry(frame_params, width=5)
        self.entry_step_linear.insert(0, "0.01")
        self.entry_step_linear.pack(side=tk.LEFT)
        
        tk.Label(frame_params, text="J步距:").pack(side=tk.LEFT)
        self.entry_step_joint = tk.Entry(frame_params, width=5)
        self.entry_step_joint.insert(0, "0.02")
        self.entry_step_joint.pack(side=tk.LEFT)

        # 3. 控制區
        frame_ctrl = tk.LabelFrame(root, text="長按移動 (Hold to Jog)", font=("Arial", 12, "bold"), fg="blue")
        frame_ctrl.pack(fill="x", padx=10, pady=5)

        f_xyz = tk.Frame(frame_ctrl)
        f_xyz.pack(pady=5)
        tk.Label(f_xyz, text="XYZ 直角座標:").pack(side=tk.LEFT)
        self.create_jog_btn(f_xyz, "X+", lambda: self.loop_xyz('x', 1), "lightblue")
        self.create_jog_btn(f_xyz, "X-", lambda: self.loop_xyz('x', -1), "lightblue")
        self.create_jog_btn(f_xyz, "Y+", lambda: self.loop_xyz('y', 1), "lightgreen")
        self.create_jog_btn(f_xyz, "Y-", lambda: self.loop_xyz('y', -1), "lightgreen")
        self.create_jog_btn(f_xyz, "Z+", lambda: self.loop_xyz('z', 1), "pink")
        self.create_jog_btn(f_xyz, "Z-", lambda: self.loop_xyz('z', -1), "pink")

        f_joint = tk.Frame(frame_ctrl)
        f_joint.pack(pady=5)
        tk.Label(f_joint, text="Joint 關節微調:").pack()
        for i in range(6):
            fr = tk.Frame(f_joint)
            fr.pack()
            tk.Label(fr, text=f"J{i+1}", width=3).pack(side=tk.LEFT)
            self.create_jog_btn(fr, "-", lambda idx=i: self.loop_joint(idx, -1), None)
            self.create_jog_btn(fr, "+", lambda idx=i: self.loop_joint(idx, 1), None)

        # 4. 錄製區
        frame_rec = tk.LabelFrame(root, text="錄製", font=("Arial", 12))
        frame_rec.pack(fill="x", padx=10, pady=10)
        tk.Button(frame_rec, text="📍 紀錄當前點位 (Record)", bg="gold", command=self.cmd_record).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_rec, text="↩️ 刪除上一點 (Delete)", command=self.cmd_delete).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_rec, text="💾 儲存檔案 (Save YAML)", bg="orange", command=self.cmd_save).pack(side=tk.RIGHT, padx=10)
        self.lbl_rec_status = tk.Label(frame_rec, text="Ready", fg="gray")
        self.lbl_rec_status.pack(side=tk.BOTTOM)

        self.update_monitor()

    def create_jog_btn(self, parent, text, loop_func, color):
        btn = tk.Button(parent, text=text, bg=color, width=5, repeatdelay=1000, repeatinterval=100)
        btn.pack(side=tk.LEFT, padx=2)
        btn.bind('<ButtonPress-1>', lambda event: self.start_jogging(loop_func))
        btn.bind('<ButtonRelease-1>', lambda event: self.stop_jogging())
        return btn

    def start_jogging(self, loop_target_func):
        if self.node.is_moving: return
        self.node.is_moving = True
        self.jog_thread = threading.Thread(target=loop_target_func)
        self.jog_thread.start()

    def stop_jogging(self):
        self.node.is_moving = False
        self.node.stop_motion()

    def loop_xyz(self, axis, sign):
        step = self.get_step_linear() * sign
        speed = self.get_speed()
        mode = self.var_coord_mode.get() 
        while self.node.is_moving:
            self.node.jog_cartesian_step(axis, step, speed, mode=mode)
            time.sleep(0.05)

    def loop_joint(self, idx, sign):
        step = self.get_step_joint() * sign
        speed = self.get_speed()
        while self.node.is_moving:
            self.node.jog_joint_step(idx, step, speed)
            time.sleep(0.05)

    # --- 新增：按鈕觸發 User Frame 設定 ---
    def cmd_set_user_frame(self):
        msg = self.node.set_current_as_user_frame()
        self.lbl_rec_status.config(text=msg, fg="blue")
        # 自動切換到 User 模式方便使用者測試
        self.var_coord_mode.set("user")

    def get_step_linear(self):
        try: return float(self.entry_step_linear.get())
        except: return 0.01
    def get_step_joint(self):
        try: return float(self.entry_step_joint.get())
        except: return 0.02
    def get_speed(self): return self.scale_speed.get()
    
    def cmd_record(self): self.lbl_rec_status.config(text=self.node.record_point(), fg="green")
    def cmd_delete(self): self.lbl_rec_status.config(text=self.node.delete_last_point(), fg="red")
    def cmd_save(self):
        f = filedialog.asksaveasfilename(defaultextension=".yaml")
        if f: self.node.save_yaml(f)
    
    def update_monitor(self):
        pose = self.node.get_current_pose_data()
        if pose['valid']:
            self.lbl_xyz.config(text=f"X:{pose['x']:.3f} Y:{pose['y']:.3f} Z:{pose['z']:.3f}")
        if self.node.current_joints:
            self.lbl_joints.config(text=f"J: {[round(x,2) for x in self.node.current_joints[:6]]}")
        self.root.after(200, self.update_monitor)

def main():
    rclpy.init()
    node = FanucMasterNode()
    t = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    t.start()
    
    root = tk.Tk()
    RobotGUI(root, node)
    root.mainloop()
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()