// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from fanuc_srvs_msgs:srv/ToolChange.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__BUILDER_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "fanuc_srvs_msgs/srv/detail/tool_change__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ToolChange_Request_get
{
public:
  explicit Init_ToolChange_Request_get(::fanuc_srvs_msgs::srv::ToolChange_Request & msg)
  : msg_(msg)
  {}
  ::fanuc_srvs_msgs::srv::ToolChange_Request get(::fanuc_srvs_msgs::srv::ToolChange_Request::_get_type arg)
  {
    msg_.get = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ToolChange_Request msg_;
};

class Init_ToolChange_Request_position_id
{
public:
  Init_ToolChange_Request_position_id()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ToolChange_Request_get position_id(::fanuc_srvs_msgs::srv::ToolChange_Request::_position_id_type arg)
  {
    msg_.position_id = std::move(arg);
    return Init_ToolChange_Request_get(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ToolChange_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ToolChange_Request>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ToolChange_Request_position_id();
}

}  // namespace fanuc_srvs_msgs


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ToolChange_Response_success
{
public:
  Init_ToolChange_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::fanuc_srvs_msgs::srv::ToolChange_Response success(::fanuc_srvs_msgs::srv::ToolChange_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ToolChange_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ToolChange_Response>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ToolChange_Response_success();
}

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__BUILDER_HPP_
