import sys
import threading
import math
import tkinter as tk
from tkinter import ttk
import numpy as np
from scipy.optimize import least_squares # 這是核心數學庫

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from moveit_msgs.srv import GetCartesianPath
from sensor_msgs.msg import JointState
from moveit_msgs.msg import RobotState
from tf2_ros import Buffer, TransformListener
import tf2_geometry_msgs 

# --- 數學轉換工具 ---
def quaternion_matrix(q):
    """將四元數 [x, y, z, w] 轉換為 3x3 旋轉矩陣"""
    x, y, z, w = q
    return np.array([
        [1 - 2*y*y - 2*z*z, 2*x*y - 2*z*w,     2*x*z + 2*y*w],
        [2*x*y + 2*z*w,     1 - 2*x*x - 2*z*z, 2*y*z - 2*x*w],
        [2*x*z - 2*y*w,     2*y*z + 2*x*w,     1 - 2*x*x - 2*y*y]
    ])

class FanucCalibrator(Node):
    def __init__(self):
        super().__init__('fanuc_calibrator')

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.current_joint_state = None
        self.create_subscription(JointState, '/joint_states', self.joint_state_callback, 10)
        self.cli_cartesian = self.create_client(GetCartesianPath, '/compute_cartesian_path')
        self.traj_pub = self.create_publisher(JointTrajectory, '/manipulator_controller/joint_trajectory', 10)

        self.base_frame = 'base_link'
        
        # --- 關鍵修改：我們要讀取的是「法蘭面」的位置，而不是 TCP ---
        # 請確認你的 TF Tree 裡，最後一個跟隨馬達動的 link 叫什麼
        # 通常是 'tool0' 或 'flange'
        self.flange_frame = 'flange'  

        # 用來儲存校正點的列表
        self.calibration_data = [] 

        self.get_logger().info('TCP 校正程式就緒！')

    def joint_state_callback(self, msg):
        self.current_joint_state = msg

    # --- 校正核心功能 ---
    def record_calibration_point(self):
        """紀錄當前法蘭面的位置與姿態"""
        try:
            if not self.tf_buffer.can_transform(self.base_frame, self.flange_frame, rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=1.0)):
                self.get_logger().warn(f"找不到 TF: {self.base_frame} -> {self.flange_frame}")
                return "TF Error"
            
            trans = self.tf_buffer.lookup_transform(self.base_frame, self.flange_frame, rclpy.time.Time())
            
            # 提取數據
            tx = trans.transform.translation.x
            ty = trans.transform.translation.y
            tz = trans.transform.translation.z
            rx = trans.transform.rotation.x
            ry = trans.transform.rotation.y
            rz = trans.transform.rotation.z
            rw = trans.transform.rotation.w
            
            # 存入列表
            data = {
                'translation': np.array([tx, ty, tz]),
                'rotation_q': np.array([rx, ry, rz, rw])
            }
            self.calibration_data.append(data)
            
            count = len(self.calibration_data)
            self.get_logger().info(f"已紀錄第 {count} 點")
            return f"成功紀錄第 {count} 點"
            
        except Exception as e:
            self.get_logger().error(f"紀錄失敗: {e}")
            return str(e)

    def calculate_tcp(self):
        """使用最小平方法計算 TCP"""
        if len(self.calibration_data) < 3:
            self.get_logger().warn("點數不足，至少需要 3 點 (建議 4 點以上)")
            return None

        # 定義誤差函數：給定一個猜測的 TCP (x,y,z)，計算所有點轉換到世界座標後，是不是都聚在一起
        def residuals(tcp_guess):
            world_points = []
            for pose in self.calibration_data:
                # 世界座標 = 法蘭面位置 + (法蘭面旋轉 * TCP偏移量)
                R = quaternion_matrix(pose['rotation_q'])
                p_world = pose['translation'] + R @ tcp_guess
                world_points.append(p_world)
            
            world_points = np.array(world_points)
            # 算出中心點 (平均值)
            center = np.mean(world_points, axis=0)
            # 計算每個點到中心點的距離 (誤差)
            distances = np.linalg.norm(world_points - center, axis=1)
            return distances

        # 初始猜測 (假設 TCP 在法蘭面中心)
        initial_guess = np.array([0.0, 0.0, 0.0])
        
        # 開始優化運算
        result = least_squares(residuals, initial_guess)
        
        if result.success:
            tcp_result = result.x
            self.get_logger().info(f"校正成功！TCP Offset: {tcp_result}")
            return tcp_result
        else:
            self.get_logger().error("校正計算失敗")
            return None

    def clear_data(self):
        self.calibration_data = []
        self.get_logger().info("已清空校正數據")

    # ... (保留原本的 move_to_home, jog_joint 等功能以便操作) ...
    def move_to_home(self):
        # ... (複製你原本的 move_to_home 程式碼) ...
        pass
    def jog_joint(self, idx, val):
        # ... (複製你原本的 jog_joint 程式碼) ...
        self.get_logger().info("Jogging...") # 簡化版
        if self.current_joint_state is None: return
        msg = JointTrajectory()
        msg.header.frame_id = self.base_frame
        msg.joint_names = self.current_joint_state.name
        point = JointTrajectoryPoint()
        current_pos = list(self.current_joint_state.position)
        if idx < len(current_pos):
            current_pos[idx] += val
            point.positions = current_pos
            point.time_from_start = rclpy.duration.Duration(seconds=0.5).to_msg()
            msg.points = [point]
            self.traj_pub.publish(msg)

# --- UI 介面 ---
class App:
    def __init__(self, root, node):
        self.node = node
        root.title("FANUC TCP 自動校正器")
        root.geometry("600x600")

        notebook = ttk.Notebook(root)
        notebook.pack(expand=True, fill='both')

        # 分頁 1: 校正介面
        f_calib = tk.Frame(notebook)
        notebook.add(f_calib, text="TCP 校正")
        self.setup_calib_tab(f_calib)

        # 分頁 2: 關節控制 (用來移動手臂)
        f_jog = tk.Frame(notebook)
        notebook.add(f_jog, text="關節控制 (Jog)")
        self.setup_jog_tab(f_jog)

    def setup_calib_tab(self, parent):
        tk.Label(parent, text="TCP 四點校正法", font=("Arial", 14, "bold")).pack(pady=10)
        tk.Label(parent, text="說明：請使用關節控制，將夾爪尖端從\n[不同角度] 碰觸同一個針尖，並按下紀錄。", fg="gray").pack()

        self.lbl_status = tk.Label(parent, text="目前紀錄點數: 0", font=("Arial", 12), fg="blue")
        self.lbl_status.pack(pady=20)

        btn_frame = tk.Frame(parent)
        btn_frame.pack()

        tk.Button(btn_frame, text="1. 紀錄當前點位", command=self.record_point, bg="lightblue", height=2, width=20).pack(pady=5)
        tk.Button(btn_frame, text="2. 開始計算 TCP", command=self.calc_tcp, bg="lightgreen", height=2, width=20).pack(pady=5)
        tk.Button(btn_frame, text="清空重來", command=self.clear, bg="pink").pack(pady=5)

        self.txt_result = tk.Text(parent, height=5, width=40)
        self.txt_result.pack(pady=10)

    def setup_jog_tab(self, parent):
        # 簡易的 Jog 介面 (J1~J6)
        tk.Label(parent, text="調整姿態以碰觸校正點").pack(pady=10)
        for i in range(6):
            f = tk.Frame(parent)
            f.pack()
            tk.Label(f, text=f"J{i+1}").pack(side=tk.LEFT)
            tk.Button(f, text="-", command=lambda idx=i: self.node.jog_joint(idx, -0.05)).pack(side=tk.LEFT)
            tk.Button(f, text="+", command=lambda idx=i: self.node.jog_joint(idx, 0.05)).pack(side=tk.LEFT)

    def record_point(self):
        msg = self.node.record_calibration_point()
        self.lbl_status.config(text=f"目前紀錄點數: {len(self.node.calibration_data)}")
        self.txt_result.insert(tk.END, msg + "\n")

    def calc_tcp(self):
        xyz = self.node.calculate_tcp()
        if xyz is not None:
            res_str = f"\n=== 校正結果 (m) ===\nX: {xyz[0]:.5f}\nY: {xyz[1]:.5f}\nZ: {xyz[2]:.5f}\n"
            res_str += "請將此數值填入 URDF 的 <joint> origin xyz 中\n"
            self.txt_result.insert(tk.END, res_str)
            self.txt_result.see(tk.END)
        else:
            self.txt_result.insert(tk.END, "計算失敗，請多紀錄幾點\n")

    def clear(self):
        self.node.clear_data()
        self.lbl_status.config(text="目前紀錄點數: 0")
        self.txt_result.delete(1.0, tk.END)

def main():
    rclpy.init()
    node = FanucCalibrator()
    t = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    t.start()
    root = tk.Tk()
    App(root, node)
    root.mainloop()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()