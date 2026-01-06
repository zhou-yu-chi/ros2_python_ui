// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from fanuc_srvs_msgs:srv/ScrewdriverMove.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_MOVE__BUILDER_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_MOVE__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "fanuc_srvs_msgs/srv/detail/screwdriver_move__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ScrewdriverMove_Request_wait
{
public:
  explicit Init_ScrewdriverMove_Request_wait(::fanuc_srvs_msgs::srv::ScrewdriverMove_Request & msg)
  : msg_(msg)
  {}
  ::fanuc_srvs_msgs::srv::ScrewdriverMove_Request wait(::fanuc_srvs_msgs::srv::ScrewdriverMove_Request::_wait_type arg)
  {
    msg_.wait = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverMove_Request msg_;
};

class Init_ScrewdriverMove_Request_position
{
public:
  Init_ScrewdriverMove_Request_position()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ScrewdriverMove_Request_wait position(::fanuc_srvs_msgs::srv::ScrewdriverMove_Request::_position_type arg)
  {
    msg_.position = std::move(arg);
    return Init_ScrewdriverMove_Request_wait(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverMove_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ScrewdriverMove_Request>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ScrewdriverMove_Request_position();
}

}  // namespace fanuc_srvs_msgs


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ScrewdriverMove_Response_success
{
public:
  Init_ScrewdriverMove_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::fanuc_srvs_msgs::srv::ScrewdriverMove_Response success(::fanuc_srvs_msgs::srv::ScrewdriverMove_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverMove_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ScrewdriverMove_Response>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ScrewdriverMove_Response_success();
}

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_MOVE__BUILDER_HPP_
