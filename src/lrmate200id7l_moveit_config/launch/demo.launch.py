from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_demo_launch
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    
    # 1. 定義 XACRO 檔案的絕對路徑 (指向 support package)
    # 這幾行是你剛剛學會的，確保它有在裡面！
    support_pkg_path = get_package_share_directory('fanuc_lrmate200id_support')
    xacro_file_path = os.path.join(support_pkg_path, 'urdf', 'lrmate200id7l.xacro')

    # 2. 建構 MoveIt 設定
    moveit_config = MoveItConfigsBuilder("fanuc_lrmate200id7l", package_name="lrmate200id7l_moveit_config") \
    .robot_description(
        file_path=xacro_file_path,  # <--- 重點：使用絕對路徑
        mappings={
            "use_fake_hardware": "true",
            "fake_sensor_commands": "true"
        }
    ) \
    .robot_description_semantic(file_path="config/fanuc_lrmate200id7l.srdf") \
    .to_moveit_configs()

    return generate_demo_launch(moveit_config)
