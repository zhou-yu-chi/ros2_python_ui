import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import Buffer, TransformListener
import yaml
import os
import sys
import threading
import math

class AdvancedRecorder(Node):
    def __init__(self):
        super().__init__('waypoint_recorder_v2')
        
        # --- 1. 關節數據監聽 ---
        self.latest_joints = None
        self.joint_names = []
        self.subscription = self.create_subscription(
            JointState,
            '/joint_states',
            self.listener_callback,
            10)
            
        # --- 2. 座標數據監聽 (TF) ---
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # 設定座標系 (跟你控制程式一樣)
        self.base_frame = 'base_link'
        self.target_frame = 'tcp' # 或者是 'tcp' / 'flange'，看你想要紀錄哪個點
        
        print("🔴 超級錄製器 V2 已啟動！")
        print(f"座標基準: {self.base_frame} -> {self.target_frame}")

    def listener_callback(self, msg):
        # 紀錄角度與名稱
        self.latest_joints = list(msg.position)
        if not self.joint_names:
            self.joint_names = msg.name

    def get_current_pose(self):
        """ 計算當前的 XYZ 和 RPY (給人類看的參考數據) """
        try:
            # 查詢 TF 樹
            trans = self.tf_buffer.lookup_transform(
                self.base_frame, 
                self.target_frame, 
                rclpy.time.Time())
            
            tx = trans.transform.translation.x
            ty = trans.transform.translation.y
            tz = trans.transform.translation.z
            
            # 四元數轉歐拉角 (只為了方便閱讀)
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w
            
            # 簡單轉換 (Roll, Pitch, Yaw)
            # 這裡省略複雜數學，只存 XYZ 供參考
            return [round(tx, 4), round(ty, 4), round(tz, 4)]
            
        except Exception as e:
            self.get_logger().warn(f"無法讀取座標: {e}")
            return ["N/A", "N/A", "N/A"]

    def save_to_file(self, waypoints, filename='waypoints.yaml'):
        with open(filename, 'w') as file:
            yaml.dump(waypoints, file, sort_keys=False)
        print(f"🎉 檔案已儲存: {os.getcwd()}/{filename}")

def main():
    rclpy.init()
    recorder = AdvancedRecorder()
    
    # 開一個執行緒在背景跑 ROS
    spinner = threading.Thread(target=rclpy.spin, args=(recorder,), daemon=True)
    spinner.start()

    saved_data = {}
    count = 1
    
    print("-------------------------------------------------")
    print("指令說明：")
    print("  [Enter] : 紀錄當前點位")
    print("  delete  : 刪除上一個點")
    print("  q       : 儲存並離開")
    print("-------------------------------------------------")

    try:
        while True:
            # 等待使用者輸入
            cmd = input(f"📍 準備紀錄 Point {count} (或輸入指令): ").strip().lower()
            
            if cmd == 'q':
                break
            
            elif cmd == 'delete':
                if count > 1:
                    count -= 1
                    del_key = f"p{count}"
                    if del_key in saved_data:
                        del saved_data[del_key]
                        print(f"🗑️ 已刪除 {del_key}")
                else:
                    print("⚠️ 沒有點位可以刪除")
                continue

            if recorder.latest_joints is None:
                print("⚠️ 等待手臂連線中...")
                continue

            # --- 核心紀錄邏輯 ---
            # 1. 抓取當前 XYZ (參考用)
            current_xyz = recorder.get_current_pose()
            
            # 2. 抓取當前 Joint (重跑用) - 只取前 6 軸
            joints = [round(x, 4) for x in recorder.latest_joints][:6]
            
            key = f"p{count}"
            
            # 3. 存成結構化的資料
            saved_data[key] = {
                'joints': joints,       # 這是給機器跑的
                'xyz_ref': current_xyz, # 這是給人看的 (Debug用)
                'description': f"Point {count}"
            }
            
            print(f"✅ 紀錄 {key} 成功!")
            print(f"   角度: {joints}")
            print(f"   位置: {current_xyz} (Base Frame)")
            
            count += 1

    except KeyboardInterrupt:
        pass
    finally:
        # 詢問檔名
        fname = input("請輸入存檔檔名 (預設 waypoints.yaml): ").strip()
        if not fname: fname = 'waypoints.yaml'
        if not fname.endswith('.yaml'): fname += '.yaml'
        
        recorder.save_to_file(saved_data, fname)
        rclpy.shutdown()

if __name__ == '__main__':
    main()