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
        
        # 1. 基礎設定
        self.base_frame = 'base_link'
        self.target_frame = 'tcp'  # 請確認你的末端 Frame 名稱
        
        # 2. 監聽 (TF & Joints)
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.current_joints = []
        self.joint_names = []
        self.sub_joints = self.create_subscription(
            JointState, '/joint_states', self.joint_callback, 10)

        # 3. 控制 (Publisher & Client)
        self.traj_pub = self.create_publisher(
            JointTrajectory, '/manipulator_controller/joint_trajectory', 10)
        self.cli_cartesian = self.create_client(
            GetCartesianPath, '/compute_cartesian_path')
        
        # 4. 錄製數據暫存
        self.recorded_waypoints = {}
        self.point_count = 1

        self.get_logger().info("Fanuc Master Node Started!")

    def joint_callback(self, msg):
        self.current_joints = list(msg.position)
        if not self.joint_names:
            self.joint_names = msg.name

    def get_current_pose_data(self):
        """ 獲取當前 XYZRPY 供 UI 顯示 """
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
                data['r'] = r
                data['p'] = p
                data['y'] = y
                data['valid'] = True
        except Exception:
            pass
        return data

    def retime_trajectory(self, trajectory, avg_speed):
        """ 根據速度參數重新計算時間 """
        new_traj = trajectory
        current_time = 0.0
        # 如果速度過低，給一個極小值避免除以零
        if avg_speed <= 0.01: avg_speed = 0.01

        for i in range(len(new_traj.points)):
            if i == 0:
                new_traj.points[i].time_from_start = rclpy.duration.Duration(seconds=0.0).to_msg()
                continue
            prev_pos = np.array(new_traj.points[i-1].positions)
            curr_pos = np.array(new_traj.points[i].positions)
            max_dist = np.max(np.abs(curr_pos - prev_pos))
            
            # 時間 = 距離 / 速度
            dt = max_dist / avg_speed
            if dt < 0.05: dt = 0.05 # 最小時間間隔
            
            current_time += dt
            seconds = int(current_time)
            nanoseconds = int((current_time - seconds) * 1e9)
            new_traj.points[i].time_from_start.sec = seconds
            new_traj.points[i].time_from_start.nanosec = nanoseconds
            new_traj.points[i].velocities = []
            new_traj.points[i].accelerations = []
        return new_traj

    # === 控制功能 ===
    def jog_joint(self, joint_idx, value, speed_factor=1.0):
        """ 關節微調 """
        if not self.current_joints: return
        
        # 基礎速度：1.0 代表約 2秒完成 10度移動
        base_duration = 1.0 / (speed_factor + 0.1) 
        
        target_pos = self.current_joints[:]
        target_pos[joint_idx] += value
        
        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = self.joint_names
        
        point = JointTrajectoryPoint()
        point.positions = target_pos
        point.time_from_start = rclpy.duration.Duration(seconds=base_duration).to_msg()
        
        msg.points = [point]
        self.traj_pub.publish(msg)

    def move_linear(self, axis, value, speed_val):
        """ 直線移動 (XYZ) """
        try:
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.target_frame, rclpy.time.Time())
        except Exception:
            self.get_logger().warn("無法獲取 TF，忽略移動指令")
            return

        target_pose = Pose()
        target_pose.position.x = trans.transform.translation.x
        target_pose.position.y = trans.transform.translation.y
        target_pose.position.z = trans.transform.translation.z
        target_pose.orientation = trans.transform.rotation

        if axis == 'x': target_pose.position.x += value
        elif axis == 'y': target_pose.position.y += value
        elif axis == 'z': target_pose.position.z += value

        req = GetCartesianPath.Request()
        req.header.frame_id = self.base_frame
        req.header.stamp = self.get_clock().now().to_msg()
        req.group_name = 'manipulator'
        req.start_state = RobotState()
        # 構建 JointState
        js = JointState()
        js.name = self.joint_names
        js.position = self.current_joints
        req.start_state.joint_state = js
        req.waypoints = [target_pose]
        req.max_step = 0.005
        req.jump_threshold = 0.0
        req.avoid_collisions = True

        future = self.cli_cartesian.call_async(req)
        # 使用 lambda 將速度參數傳入 callback
        future.add_done_callback(lambda f: self.execute_linear_callback(f, speed_val))

    def execute_linear_callback(self, future, speed_val):
        try:
            response = future.result()
            if response.fraction < 0.8:
                self.get_logger().warn("路徑規劃不完整，取消移動")
                return
            
            traj = response.solution.joint_trajectory
            # 將 UI 的 0.1~1.0 速度 映射到 實際弧度/秒 (例如 0.05 ~ 0.5 rad/s)
            real_speed = speed_val * 0.5 
            traj = self.retime_trajectory(traj, avg_speed=real_speed)
            
            traj.header.frame_id = self.base_frame
            self.traj_pub.publish(traj)
        except Exception as e:
            self.get_logger().error(f"執行失敗: {e}")

    # === 錄製功能 ===
    def record_point(self):
        """ 紀錄當前點位 """
        if not self.current_joints:
            return "失敗: 無關節數據"
        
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
            if key in self.recorded_waypoints:
                del self.recorded_waypoints[key]
                return f"🗑️ 已刪除 {key}"
        return "⚠️ 無點可刪"

    def save_yaml(self, filename):
        try:
            with open(filename, 'w') as file:
                yaml.dump(self.recorded_waypoints, file, sort_keys=False)
            return True
        except Exception as e:
            print(e)
            return False

# --- UI 介面 ---
class RobotGUI:
    def __init__(self, root, node):
        self.root = root
        self.node = node
        self.root.title("Fanuc 整合控制台 V3")
        self.root.geometry("700x650")

        # === 1. 狀態顯示區 (Monitor) ===
        frame_status = tk.LabelFrame(root, text="手臂狀態監控", font=("Arial", 12, "bold"))
        frame_status.pack(fill="x", padx=10, pady=5)
        
        self.lbl_xyz = tk.Label(frame_status, text="XYZ: 讀取中...", font=("Consolas", 11), fg="blue")
        self.lbl_xyz.pack(anchor="w", padx=5)
        self.lbl_joints = tk.Label(frame_status, text="Joints: 等待連線...", font=("Consolas", 10))
        self.lbl_joints.pack(anchor="w", padx=5)

        # === 2. 參數設定區 (Settings) ===
        frame_settings = tk.LabelFrame(root, text="移動參數設定", font=("Arial", 12, "bold"))
        frame_settings.pack(fill="x", padx=10, pady=5)
        
        # 速度控制
        tk.Label(frame_settings, text="移動速度 (Slow <-> Fast):").pack(side=tk.LEFT, padx=5)
        self.scale_speed = tk.Scale(frame_settings, from_=0.1, to=1.0, resolution=0.1, orient=tk.HORIZONTAL, length=150)
        self.scale_speed.set(0.3) # 預設速度
        self.scale_speed.pack(side=tk.LEFT, padx=5)

        # 步伐控制
        tk.Label(frame_settings, text="|   線性步距(m):").pack(side=tk.LEFT, padx=5)
        self.entry_step_linear = tk.Entry(frame_settings, width=5)
        self.entry_step_linear.insert(0, "0.05") # 預設 5cm
        self.entry_step_linear.pack(side=tk.LEFT)

        tk.Label(frame_settings, text="關節步距(rad):").pack(side=tk.LEFT, padx=5)
        self.entry_step_joint = tk.Entry(frame_settings, width=5)
        self.entry_step_joint.insert(0, "0.05") # 預設約 3度
        self.entry_step_joint.pack(side=tk.LEFT)

        # === 3. 移動控制區 (Control) ===
        frame_ctrl = tk.LabelFrame(root, text="手動控制 (Jog)", font=("Arial", 12, "bold"))
        frame_ctrl.pack(fill="x", padx=10, pady=5)

        # XYZ 控制
        f_xyz = tk.Frame(frame_ctrl)
        f_xyz.pack(pady=5)
        tk.Label(f_xyz, text="直角座標 (XYZ): ").pack(side=tk.LEFT)
        self.btn_xyz(f_xyz, "X+", 'x', 1, "lightblue")
        self.btn_xyz(f_xyz, "X-", 'x', -1, "lightblue")
        self.btn_xyz(f_xyz, "Y+", 'y', 1, "lightgreen")
        self.btn_xyz(f_xyz, "Y-", 'y', -1, "lightgreen")
        self.btn_xyz(f_xyz, "Z+", 'z', 1, "pink")
        self.btn_xyz(f_xyz, "Z-", 'z', -1, "pink")

        # Joint 控制
        f_joint = tk.Frame(frame_ctrl)
        f_joint.pack(pady=5)
        tk.Label(f_joint, text="關節微調 (J1-J6): ").pack()
        
        for i in range(6):
            fr = tk.Frame(f_joint)
            fr.pack()
            tk.Label(fr, text=f"J{i+1}", width=3).pack(side=tk.LEFT)
            tk.Button(fr, text="-", width=4, command=lambda idx=i: self.cmd_jog_joint(idx, -1)).pack(side=tk.LEFT)
            tk.Button(fr, text="+", width=4, command=lambda idx=i: self.cmd_jog_joint(idx, 1)).pack(side=tk.LEFT)

        # === 4. 錄製控制區 (Recorder) ===
        frame_rec = tk.LabelFrame(root, text="點位錄製器", font=("Arial", 12, "bold"), fg="darkred")
        frame_rec.pack(fill="x", padx=10, pady=10)

        tk.Button(frame_rec, text="📍 紀錄當前點位 (Record)", bg="gold", command=self.cmd_record, font=("Arial", 10)).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(frame_rec, text="↩️ 刪除上一點 (Delete)", command=self.cmd_delete, font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_rec, text="💾 儲存檔案 (Save YAML)", bg="orange", command=self.cmd_save, font=("Arial", 10)).pack(side=tk.RIGHT, padx=10)

        self.lbl_rec_status = tk.Label(frame_rec, text="等待指令...", fg="gray")
        self.lbl_rec_status.pack(side=tk.BOTTOM, fill="x")

        # 啟動定期更新
        self.update_monitor()

    # --- UI 邏輯函式 ---
    def btn_xyz(self, parent, text, axis, sign, color):
        tk.Button(parent, text=text, bg=color, width=6, 
                  command=lambda: self.cmd_move_linear(axis, sign)).pack(side=tk.LEFT, padx=2)

    def get_step_linear(self):
        try: return float(self.entry_step_linear.get())
        except: return 0.05

    def get_step_joint(self):
        try: return float(self.entry_step_joint.get())
        except: return 0.05

    def get_speed(self):
        return self.scale_speed.get()

    def update_monitor(self):
        # 1. 更新 XYZ
        pose = self.node.get_current_pose_data()
        if pose['valid']:
            txt = f"X:{pose['x']:.3f}  Y:{pose['y']:.3f}  Z:{pose['z']:.3f}\n" \
                  f"R:{pose['r']:.3f}  P:{pose['p']:.3f}  Y:{pose['y']:.3f}"
            self.lbl_xyz.config(text=txt, fg="black")
        else:
            self.lbl_xyz.config(text="XYZ: 無法獲取 TF 座標", fg="red")

        # 2. 更新 Joints
        if self.node.current_joints:
            j_txt = " | ".join([f"{x:.3f}" for x in self.node.current_joints[:6]])
            self.lbl_joints.config(text=f"Joints: [{j_txt}]")
        
        self.root.after(200, self.update_monitor) # 每 0.2 秒刷新一次

    # --- 按鈕觸發 ---
    def cmd_move_linear(self, axis, sign):
        step = self.get_step_linear() * sign
        speed = self.get_speed()
        self.node.move_linear(axis, step, speed)

    def cmd_jog_joint(self, idx, sign):
        step = self.get_step_joint() * sign
        speed = self.get_speed()
        self.node.jog_joint(idx, step, speed)

    def cmd_record(self):
        msg = self.node.record_point()
        self.lbl_rec_status.config(text=msg, fg="green")

    def cmd_delete(self):
        msg = self.node.delete_last_point()
        self.lbl_rec_status.config(text=msg, fg="red")

    def cmd_save(self):
        filename = filedialog.asksaveasfilename(
            initialdir=os.getcwd(),
            title="儲存 Waypoints",
            initialfile="waypoints.yaml",
            defaultextension=".yaml",
            filetypes=(("YAML files", "*.yaml"), ("All files", "*.*"))
        )
        if filename:
            success = self.node.save_yaml(filename)
            if success:
                messagebox.showinfo("成功", f"檔案已儲存至:\n{filename}")
            else:
                messagebox.showerror("錯誤", "存檔失敗")

def main():
    rclpy.init()
    node = FanucMasterNode()
    
    # 背景執行 ROS
    t = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    t.start()
    
    # 前景執行 UI
    root = tk.Tk()
    app = RobotGUI(root, node)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()