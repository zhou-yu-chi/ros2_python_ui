// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from fanuc_srvs_msgs:srv/ToolChange.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Request __attribute__((deprecated))
#else
# define DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Request __declspec(deprecated)
#endif

namespace fanuc_srvs_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ToolChange_Request_
{
  using Type = ToolChange_Request_<ContainerAllocator>;

  explicit ToolChange_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->position_id = 0ll;
      this->get = false;
    }
  }

  explicit ToolChange_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->position_id = 0ll;
      this->get = false;
    }
  }

  // field types and members
  using _position_id_type =
    int64_t;
  _position_id_type position_id;
  using _get_type =
    bool;
  _get_type get;

  // setters for named parameter idiom
  Type & set__position_id(
    const int64_t & _arg)
  {
    this->position_id = _arg;
    return *this;
  }
  Type & set__get(
    const bool & _arg)
  {
    this->get = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Request
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Request
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ToolChange_Request_ & other) const
  {
    if (this->position_id != other.position_id) {
      return false;
    }
    if (this->get != other.get) {
      return false;
    }
    return true;
  }
  bool operator!=(const ToolChange_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ToolChange_Request_

// alias to use template instance with default allocator
using ToolChange_Request =
  fanuc_srvs_msgs::srv::ToolChange_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace fanuc_srvs_msgs


#ifndef _WIN32
# define DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Response __attribute__((deprecated))
#else
# define DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Response __declspec(deprecated)
#endif

namespace fanuc_srvs_msgs
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct ToolChange_Response_
{
  using Type = ToolChange_Response_<ContainerAllocator>;

  explicit ToolChange_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
    }
  }

  explicit ToolChange_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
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
    fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Response
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__fanuc_srvs_msgs__srv__ToolChange_Response
    std::shared_ptr<fanuc_srvs_msgs::srv::ToolChange_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const ToolChange_Response_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    return true;
  }
  bool operator!=(const ToolChange_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct ToolChange_Response_

// alias to use template instance with default allocator
using ToolChange_Response =
  fanuc_srvs_msgs::srv::ToolChange_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace fanuc_srvs_msgs

namespace fanuc_srvs_msgs
{

namespace srv
{

struct ToolChange
{
  using Request = fanuc_srvs_msgs::srv::ToolChange_Request;
  using Response = fanuc_srvs_msgs::srv::ToolChange_Response;
};

}  // namespace srv

}  // namespace fanuc_srvs_msgs

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_HPP_
