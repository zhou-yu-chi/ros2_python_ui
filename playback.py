import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint
import yaml
import time
import os

class WaypointPlayer(Node):
    def __init__(self):
        super().__init__('waypoint_player')
        self._action_client = ActionClient(self, MoveGroup, 'move_action')

    def load_waypoints(self):
        # 讀取剛剛錄製的檔案
        filename = 'my_waypoints.yaml'
        if not os.path.exists(filename):
            print(f"❌ 找不到檔案: {filename}，請確認你有先按 'q' 存檔！")
            return None
        
        with open(filename, 'r') as file:
            data = yaml.safe_load(file)
        return data['waypoints']

    def move_to_joints(self, joint_values):
        goal_msg = MoveGroup.Goal()
        goal_msg.request.group_name = 'manipulator'
        goal_msg.request.max_velocity_scaling_factor = 0.3 # ⚠️ 速度 10% 安全第一
        goal_msg.request.allowed_planning_time = 5.0
        
        constraints = Constraints()
        # 你的手臂關節名稱 (依據你的 Log 確認是 joint_1 ~ joint_6)
        joint_names = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6']
        
        for i in range(6):
            jc = JointConstraint()
            jc.joint_name = joint_names[i]
            jc.position = float(joint_values[i])
            jc.tolerance_above = 0.01
            jc.tolerance_below = 0.01
            jc.weight = 1.0
            constraints.joint_constraints.append(jc)

        goal_msg.request.goal_constraints.append(constraints)

        print("連線伺服器中...")
        self._action_client.wait_for_server()
        
        print(f"🚀 前往目標: {joint_values}")
        future = self._action_client.send_goal_async(goal_msg)
        
        # 等待結果
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.1)
            if future.done():
                break
        
        goal_handle = future.result()
        if not goal_handle.accepted:
            print("❌ 指令被拒絕")
            return False

        result_future = goal_handle.get_result_async()
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.1)
            if result_future.done():
                break
        
        result = result_future.result().result
        if result.error_code.val == 1:
            print("✅ 到達！")
            return True
        else:
            print(f"⚠️ 失敗 (錯誤碼: {result.error_code.val})")
            return False

def main(args=None):
    rclpy.init(args=args)
    player = WaypointPlayer()
    
    # 1. 讀取檔案
    points = player.load_waypoints()
    
    if points:
        print(f"📂 讀取到 {len(points)} 個點位，準備執行...")
        time.sleep(1)

        # 2. 依序執行 p1, p2, p3...
        for name, angles in points.items():
            print(f"\n--- 正在前往 {name} ---")
            success = player.move_to_joints(angles)
            if success:
                time.sleep(1.0) # 到達後停 1 秒
            else:
                break
    
    print("🎉 任務結束！")
    rclpy.shutdown()

if __name__ == '__main__':
    main()
