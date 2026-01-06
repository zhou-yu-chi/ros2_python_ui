// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from fanuc_srvs_msgs:srv/ScrewdriverScrew.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__BUILDER_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "fanuc_srvs_msgs/srv/detail/screwdriver_screw__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ScrewdriverScrew_Request_wait
{
public:
  explicit Init_ScrewdriverScrew_Request_wait(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request & msg)
  : msg_(msg)
  {}
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request wait(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request::_wait_type arg)
  {
    msg_.wait = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request msg_;
};

class Init_ScrewdriverScrew_Request_screw_length
{
public:
  explicit Init_ScrewdriverScrew_Request_screw_length(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request & msg)
  : msg_(msg)
  {}
  Init_ScrewdriverScrew_Request_wait screw_length(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request::_screw_length_type arg)
  {
    msg_.screw_length = std::move(arg);
    return Init_ScrewdriverScrew_Request_wait(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request msg_;
};

class Init_ScrewdriverScrew_Request_force
{
public:
  Init_ScrewdriverScrew_Request_force()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ScrewdriverScrew_Request_screw_length force(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request::_force_type arg)
  {
    msg_.force = std::move(arg);
    return Init_ScrewdriverScrew_Request_screw_length(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ScrewdriverScrew_Request_force();
}

}  // namespace fanuc_srvs_msgs


namespace fanuc_srvs_msgs
{

namespace srv
{

namespace builder
{

class Init_ScrewdriverScrew_Response_success
{
public:
  Init_ScrewdriverScrew_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Response success(::fanuc_srvs_msgs::srv::ScrewdriverScrew_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::fanuc_srvs_msgs::srv::ScrewdriverScrew_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>()
{
  return fanuc_srvs_msgs::srv::builder::Init_ScrewdriverScrew_Response_success();
}

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__BUILDER_HPP_
