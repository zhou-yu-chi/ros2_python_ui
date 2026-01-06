// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from fanuc_srvs_msgs:srv/GripperMove.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__BUILDER_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "fanuc_srvs_msgs/srv/detail/gripper_move__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_GripperMove_Request_effort
{
public:
  explicit Init_GripperMove_Request_effort(::fanuc_srvs_msgs::srv::GripperMove_Request & msg)
  : msg_(msg)
  {}
  ::fanuc_srvs_msgs::srv::GripperMove_Request effort(::fanuc_srvs_msgs::srv::GripperMove_Request::_effort_type arg)
  {
    msg_.effort = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::GripperMove_Request msg_;
};

class Init_GripperMove_Request_velocity
{
public:
  explicit Init_GripperMove_Request_velocity(::fanuc_srvs_msgs::srv::GripperMove_Request & msg)
  : msg_(msg)
  {}
  Init_GripperMove_Request_effort velocity(::fanuc_srvs_msgs::srv::GripperMove_Request::_velocity_type arg)
  {
    msg_.velocity = std::move(arg);
    return Init_GripperMove_Request_effort(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::GripperMove_Request msg_;
};

class Init_GripperMove_Request_position
{
public:
  Init_GripperMove_Request_position()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GripperMove_Request_velocity position(::fanuc_srvs_msgs::srv::GripperMove_Request::_position_type arg)
  {
    msg_.position = std::move(arg);
    return Init_GripperMove_Request_velocity(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::GripperMove_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::GripperMove_Request>()
{
  return fanuc_srvs_msgs::srv::builder::Init_GripperMove_Request_position();
}

}  // namespace fanuc_srvs_msgs


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_GripperMove_Response_success
{
public:
  Init_GripperMove_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::fanuc_srvs_msgs::srv::GripperMove_Response success(::fanuc_srvs_msgs::srv::GripperMove_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::GripperMove_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::GripperMove_Response>()
{
  return fanuc_srvs_msgs::srv::builder::Init_GripperMove_Response_success();
}

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__BUILDER_HPP_
