cmake_minimum_required(VERSION 3.5)
project(fanuc_lrmate200id_support)

# 尋找依賴
find_package(ament_cmake REQUIRED)

# 安裝資料夾 (讓 ROS 2 找得到 urdf 和 meshes)
install(
  DIRECTORY config meshes urdf
  DESTINATION share/${PROJECT_NAME}
)

# 匯出依賴
ament_package()
