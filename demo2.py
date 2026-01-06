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
    import numpy as np
    R = np.array([
        [1 - 2*qy**2 - 2*qz**2,  2*qx*qy - 2*qz*qw,      2*qx*qz + 2*qy*qw],
        [2*qx*qy + 2*qz*qw,      1 - 2*qx**2 - 2*qz**2,  2*qy*qz - 2*qx*qw],
        [2*qx*qz - 2*qy*qw,      2*qy*qz + 2*qx*qw,      1 - 2*qx**2 - 2*qy**2]
    ])
    return R


# --- 數學工具 ---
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

class FanucMasterNode(Node):
    def __init__(self):
        super().__init__('fanuc_master_control')
        
        self.base_frame = 'base_link'
        self.target_frame = 'tcp'
        
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.current_joints = []
        self.joint_names = []
        self.sub_joints = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10)

        self.traj_pub = self.create_publisher(
            JointTrajectory, '/manipulator_controller/joint_trajectory', 10)
        self.cli_cartesian = self.create_client(
            GetCartesianPath, '/compute_cartesian_path')
        
        self.recorded_waypoints = {}
        self.point_count = 1

        # --- 新增：控制旗標 ---
        self.is_moving = False  # 用來判斷是否正在長按中

        # --- 新增：使用者座標矩陣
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

    

    # === [核心功能] 強制停止 ===
    def stop_motion(self):
        """ 立即發送當前位置指令，讓手臂急煞 """
        if not self.current_joints: return
        
        # 停止旗標，中止迴圈
        self.is_moving = False
        
        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.joint_names
        
        point = JointTrajectoryPoint()
        point.positions = self.current_joints # 停在當前位置
        # 極短時間完成 (達到急煞效果)
        point.time_from_start = rclpy.duration.Duration(seconds=0.1).to_msg()
        
        msg.points = [point]
        self.traj_pub.publish(msg)
        # self.get_logger().info("🛑 STOP!")

    # === [核心功能] 關節移動 (單次微量) ===
    def jog_joint_step(self, joint_idx, step, speed_factor):
        """ 執行一次微小的關節移動 """
        if not self.current_joints: return
        
        target_pos = self.current_joints[:]
        target_pos[joint_idx] += step
        
        # 根據速度計算時間 (動態調整)
        # 速度越快 (1.0)，時間越短 (0.1s)，反應越靈敏
        # 速度越慢 (0.1)，時間越長 (0.5s)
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

    # === [核心功能] XYZ 移動 (單次微量) ===
    def jog_cartesian_step(self, axis, step, speed_val, mode='base'):
        """ 
        mode: 'base' (世界座標) 或 'tool' (工具座標)
        """
        try:
            # 1. 取得當前手臂在 Base 下的姿態
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.target_frame, rclpy.time.Time())
        except Exception:
            return

        # 準備當前位置與姿態
        target_pose = Pose()
        target_pose.position.x = trans.transform.translation.x
        target_pose.position.y = trans.transform.translation.y
        target_pose.position.z = trans.transform.translation.z
        target_pose.orientation = trans.transform.rotation

        # === 關鍵修改開始 ===
        dx, dy, dz = 0.0, 0.0, 0.0
        
        # 判斷移動哪一軸
        if axis == 'x': dx = step
        elif axis == 'y': dy = step
        elif axis == 'z': dz = step

        if mode == 'base':
            # [Base 模式] 直接加在對應軸上
            target_pose.position.x += dx
            target_pose.position.y += dy
            target_pose.position.z += dz
            
        elif mode == 'tool':
            # [Tool 模式] 需考慮當前角度 (旋轉矩陣運算)
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w
            
            # 1. 取得旋轉矩陣 (代表當前夾爪的姿態)
            R = quaternion_to_matrix(qx, qy, qz, qw)
            
            # 2. 建立區域移動向量 (Local Vector)
            local_move = np.array([dx, dy, dz])
            
            # 3. 矩陣乘法：轉成全域移動向量 (Global Vector)
            # Global = Rotation * Local
            global_move = np.dot(R, local_move)
            
            # 4. 加回當前位置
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
        req.max_step = 0.01  # 步長切細一點比較流暢
        req.jump_threshold = 0.0
        req.avoid_collisions = True

        # 因為要連續移動，這裡改用同步呼叫 (Synchronous) 以避免請求堆積
        future = self.cli_cartesian.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=0.5)
        
        if future.result() and future.result().fraction > 0.8:
            traj = future.result().solution.joint_trajectory
            # 速度越高，執行時間縮放越小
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
            if dt < 0.02: dt = 0.02 # 允許更小的時間間隔
            current_time += dt
            seconds = int(current_time)
            nanoseconds = int((current_time - seconds) * 1e9)
            new_traj.points[i].time_from_start.sec = seconds
            new_traj.points[i].time_from_start.nanosec = nanoseconds
        return new_traj

    # 錄製與存檔功能保持不變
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

# --- UI 介面 ---
class RobotGUI:
    def __init__(self, root, node):
        self.root = root
        self.node = node
        self.root.title("Fanuc 長按移動控制台 (Hold-to-Jog)")
        self.root.geometry("700x650")
        
        # 用來管理長按的執行緒
        self.jog_thread = None

        # 1. 狀態監控
        frame_status = tk.LabelFrame(root, text="手臂狀態監控", font=("Arial", 12, "bold"))
        frame_status.pack(fill="x", padx=10, pady=5)
        self.lbl_xyz = tk.Label(frame_status, text="XYZ: ...", font=("Consolas", 11), fg="blue")
        self.lbl_xyz.pack(anchor="w", padx=5)
        self.lbl_joints = tk.Label(frame_status, text="Joints: ...", font=("Consolas", 10))
        self.lbl_joints.pack(anchor="w", padx=5)

        # === 修改 2. 參數設定區 (Settings) ===
        frame_settings = tk.LabelFrame(root, text="參數設定", font=("Arial", 12, "bold"))
        frame_settings.pack(fill="x", padx=10, pady=5)

        # --- 新增：座標系選擇 ---
        frame_coord = tk.Frame(frame_settings)
        frame_coord.pack(side=tk.TOP, fill="x", pady=5)
        tk.Label(frame_coord, text="座標系模式: ", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        # 變數用來存使用者選了哪個 (base 或 tool)
        self.var_coord_mode = tk.StringVar(value="base") 
        
        tk.Radiobutton(frame_coord, text="🌍 世界 (Base)", variable=self.var_coord_mode, value="base", 
                       font=("Arial", 10), bg="lightgray").pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(frame_coord, text="🔧 工具 (Tool)", variable=self.var_coord_mode, value="tool", 
                       font=("Arial", 10), bg="lightyellow").pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_settings, text="移動速度:").pack(side=tk.LEFT, padx=5)
        self.scale_speed = tk.Scale(frame_settings, from_=0.1, to=1.0, resolution=0.1, orient=tk.HORIZONTAL, length=150)
        self.scale_speed.set(0.3)
        self.scale_speed.pack(side=tk.LEFT, padx=5)

        tk.Label(frame_settings, text="| 線性每次步距(m):").pack(side=tk.LEFT, padx=5)
        self.entry_step_linear = tk.Entry(frame_settings, width=5)
        self.entry_step_linear.insert(0, "0.01") # 改小一點，長按時會比較順
        self.entry_step_linear.pack(side=tk.LEFT)

        tk.Label(frame_settings, text="關節每次步距(rad):").pack(side=tk.LEFT, padx=5)
        self.entry_step_joint = tk.Entry(frame_settings, width=5)
        self.entry_step_joint.insert(0, "0.02") # 改小一點
        self.entry_step_joint.pack(side=tk.LEFT)

        # 3. 控制區
        frame_ctrl = tk.LabelFrame(root, text="長按移動 (Hold to Jog)", font=("Arial", 12, "bold"), fg="blue")
        frame_ctrl.pack(fill="x", padx=10, pady=5)

        # XYZ
        f_xyz = tk.Frame(frame_ctrl)
        f_xyz.pack(pady=5)
        tk.Label(f_xyz, text="XYZ 直角座標:").pack(side=tk.LEFT)
        self.create_jog_btn(f_xyz, "X+", lambda: self.loop_xyz('x', 1), "lightblue")
        self.create_jog_btn(f_xyz, "X-", lambda: self.loop_xyz('x', -1), "lightblue")
        self.create_jog_btn(f_xyz, "Y+", lambda: self.loop_xyz('y', 1), "lightgreen")
        self.create_jog_btn(f_xyz, "Y-", lambda: self.loop_xyz('y', -1), "lightgreen")
        self.create_jog_btn(f_xyz, "Z+", lambda: self.loop_xyz('z', 1), "pink")
        self.create_jog_btn(f_xyz, "Z-", lambda: self.loop_xyz('z', -1), "pink")

        # Joints
        f_joint = tk.Frame(frame_ctrl)
        f_joint.pack(pady=5)
        tk.Label(f_joint, text="Joint 關節微調:").pack()
        for i in range(6):
            fr = tk.Frame(f_joint)
            fr.pack()
            tk.Label(fr, text=f"J{i+1}", width=3).pack(side=tk.LEFT)
            # 使用 create_jog_btn 來建立有長按功能的按鈕
            self.create_jog_btn(fr, "-", lambda idx=i: self.loop_joint(idx, -1), None)
            self.create_jog_btn(fr, "+", lambda idx=i: self.loop_joint(idx, 1), None)

        # 4. 錄製區
        frame_rec = tk.LabelFrame(root, text="錄製", font=("Arial", 12))
        frame_rec.pack(fill="x", padx=10, pady=10)
        tk.Button(frame_rec, text="📍 Record", bg="gold", command=self.cmd_record).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_rec, text="↩️ Delete", command=self.cmd_delete).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_rec, text="💾 Save", bg="orange", command=self.cmd_save).pack(side=tk.RIGHT, padx=10)
        self.lbl_rec_status = tk.Label(frame_rec, text="Ready", fg="gray")
        self.lbl_rec_status.pack(side=tk.BOTTOM)

        self.update_monitor()

    # === 關鍵：建立長按按鈕 ===
    def create_jog_btn(self, parent, text, loop_func, color):
        btn = tk.Button(parent, text=text, bg=color, width=5, repeatdelay=1000, repeatinterval=100)
        btn.pack(side=tk.LEFT, padx=2)
        
        # 綁定按下與放開事件
        btn.bind('<ButtonPress-1>', lambda event: self.start_jogging(loop_func))
        btn.bind('<ButtonRelease-1>', lambda event: self.stop_jogging())
        return btn

    # === 長按邏輯核心 ===
    def start_jogging(self, loop_target_func):
        """ 按下時觸發：啟動執行緒 """
        if self.node.is_moving: return # 防止重複觸發
        
        self.node.is_moving = True
        # 開一個背景執行緒去跑 while 迴圈
        self.jog_thread = threading.Thread(target=loop_target_func)
        self.jog_thread.start()

    def stop_jogging(self):
        """ 放開時觸發：停止旗標並急煞 """
        self.node.is_moving = False # 這會讓 while 迴圈停止
        self.node.stop_motion()     # 這會發送急煞指令

    # === 迴圈函數 (在背景執行) ===
    def loop_xyz(self, axis, sign):
        step = self.get_step_linear() * sign
        speed = self.get_speed()
        # 取得當前選定的模式
        mode = self.var_coord_mode.get() 
        
        while self.node.is_moving:
            # 傳入 mode 參數
            self.node.jog_cartesian_step(axis, step, speed, mode=mode)
            time.sleep(0.05)

    def loop_joint(self, idx, sign):
        step = self.get_step_joint() * sign
        speed = self.get_speed()
        
        while self.node.is_moving:
            self.node.jog_joint_step(idx, step, speed)
            time.sleep(0.05)

    # --- 其他輔助 ---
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