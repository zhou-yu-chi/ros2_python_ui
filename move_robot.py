import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, PositionConstraint, OrientationConstraint

# 設定轉動角度 (單位是弧度 radian)
# 1.57 = 90度, 0.785 = 45度, 0 = 0度
TARGET_J1 = 0.7  # 讓第一軸轉大約 40 度
TARGET_J2 = 0.0
TARGET_J3 = 0.0
TARGET_J4 = 0.0
TARGET_J5 = 0.0
TARGET_J6 = 0.0

class SimpleMover(Node):
    def __init__(self):
        super().__init__('simple_fanuc_mover')
        self._action_client = ActionClient(self, MoveGroup, 'move_action')

    def send_goal(self):
        print("正在連接 MoveIt Server...")
        self._action_client.wait_for_server()
        print("已連接！準備發送指令...")

        # --- 建立目標訊息 ---
        goal_msg = MoveGroup.Goal()
        
        # 1. 設定規劃群組名稱 (通常是 manipulator)
        goal_msg.request.group_name = 'manipulator'
        
        # 2. 設定這是一次性的移動
        goal_msg.request.num_planning_attempts = 10
        goal_msg.request.allowed_planning_time = 5.0
        goal_msg.request.max_velocity_scaling_factor = 0.1  # ⚠️ 速度 10% (安全第一)
        goal_msg.request.max_acceleration_scaling_factor = 0.1

        # 3. 設定目標關節角度 (Joint Constraints)
        constraints = Constraints()
        
        # 建立 6 個關節的目標
        joint_names = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6']
        target_values = [TARGET_J1, TARGET_J2, TARGET_J3, TARGET_J4, TARGET_J5, TARGET_J6]

        for i in range(6):
            jc = JointConstraint()
            jc.joint_name = joint_names[i]
            jc.position = float(target_values[i])
            jc.tolerance_above = 0.01
            jc.tolerance_below = 0.01
            jc.weight = 1.0
            constraints.joint_constraints.append(jc)

        goal_msg.request.goal_constraints.append(constraints)

        # --- 發送指令 ---
        print(f"目標設定: J1轉到 {TARGET_J1} 弧度")
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            print('❌ 指令被拒絕 (可能手臂正在忙或是急停沒開)')
            return

        print('✅ 指令已接收，手臂開始移動...')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        # error_code 1 代表成功 (SUCCESS)
        if result.error_code.val == 1:
            print('🎉 移動成功！任務完成！')
        else:
            print(f'⚠️ 移動結束，但狀態碼為: {result.error_code.val}')
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    mover = SimpleMover()
    mover.send_goal()
    rclpy.spin(mover)

if __name__ == '__main__':
    main()