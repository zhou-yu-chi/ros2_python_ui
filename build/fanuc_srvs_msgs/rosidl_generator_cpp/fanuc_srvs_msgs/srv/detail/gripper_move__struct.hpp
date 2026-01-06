// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from fanuc_srvs_msgs:srv/GripperMove.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__STRUCT_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Request __attribute__((deprecated))
#else
# define DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Request __declspec(deprecated)
#endif

namespace fanuc_srvs_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct GripperMove_Request_
{
  using Type = GripperMove_Request_<ContainerAllocator>;

  explicit GripperMove_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->position = 0ll;
      this->velocity = 0ll;
      this->effort = 0ll;
    }
  }

  explicit GripperMove_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->position = 0ll;
      this->velocity = 0ll;
      this->effort = 0ll;
    }
  }

  // field types and members
  using _position_type =
    int64_t;
  _position_type position;
  using _velocity_type =
    int64_t;
  _velocity_type velocity;
  using _effort_type =
    int64_t;
  _effort_type effort;

  // setters for named parameter idiom
  Type & set__position(
    const int64_t & _arg)
  {
    this->position = _arg;
    return *this;
  }
  Type & set__velocity(
    const int64_t & _arg)
  {
    this->velocity = _arg;
    return *this;
  }
  Type & set__effort(
    const int64_t & _arg)
  {
    this->effort = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Request
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Request
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const GripperMove_Request_ & other) const
  {
    if (this->position != other.position) {
      return false;
    }
    if (this->velocity != other.velocity) {
      return false;
    }
    if (this->effort != other.effort) {
      return false;
    }
    return true;
  }
  bool operator!=(const GripperMove_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct GripperMove_Request_

// alias to use template instance with default allocator
using GripperMove_Request =
  fanuc_srvs_msgs::srv::GripperMove_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace fanuc_srvs_msgs


#ifndef _WIN32
# define DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Response __attribute__((deprecated))
#else
# define DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Response __declspec(deprecated)
#endif

namespace fanuc_srvs_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct GripperMove_Response_
{
  using Type = GripperMove_Response_<ContainerAllocator>;

  explicit GripperMove_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
    }
  }

  explicit GripperMove_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
    }
  }

  // field types and members
  using _success_type =
    bool;
  _success_type success;

  // setters for named parameter idiom
  Type & set__success(
    const bool & _arg)
  {
    this->success = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Response
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__fanuc_srvs_msgs__srv__GripperMove_Response
    std::shared_ptr<fanuc_srvs_msgs::srv::GripperMove_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const GripperMove_Response_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    return true;
  }
  bool operator!=(const GripperMove_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct GripperMove_Response_

// alias to use template instance with default allocator
using GripperMove_Response =
  fanuc_srvs_msgs::srv::GripperMove_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace fanuc_srvs_msgs

namespace fanuc_srvs_msgs
{

namespace srv
{

struct GripperMove
{
  using Request = fanuc_srvs_msgs::srv::GripperMove_Request;
  using Response = fanuc_srvs_msgs::srv::GripperMove_Response;
};

}  // namespace srv

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__GRIPPER_MOVE__STRUCT_HPP_
