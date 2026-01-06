// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from fanuc_srvs_msgs:srv/ScrewdriverScrew.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__TRAITS_HPP_
#define FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "fanuc_srvs_msgs/srv/detail/screwdriver_screw__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace fanuc_srvs_msgs
{

namespace srv
{

inline void to_flow_style_yaml(
  const ScrewdriverScrew_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: force
  {
    out << "force: ";
    rosidl_generator_traits::value_to_yaml(msg.force, out);
    out << ", ";
  }

  // member: screw_length
  {
    out << "screw_length: ";
    rosidl_generator_traits::value_to_yaml(msg.screw_length, out);
    out << ", ";
  }

  // member: wait
  {
    out << "wait: ";
    rosidl_generator_traits::value_to_yaml(msg.wait, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ScrewdriverScrew_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: force
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "force: ";
    rosidl_generator_traits::value_to_yaml(msg.force, out);
    out << "\n";
  }

  // member: screw_length
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "screw_length: ";
    rosidl_generator_traits::value_to_yaml(msg.screw_length, out);
    out << "\n";
  }

  // member: wait
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "wait: ";
    rosidl_generator_traits::value_to_yaml(msg.wait, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ScrewdriverScrew_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace fanuc_srvs_msgs

namespace rosidl_generator_traits
{

[[deprecated("use fanuc_srvs_msgs::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const fanuc_srvs_msgs::srv::ScrewdriverScrew_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  fanuc_srvs_msgs::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use fanuc_srvs_msgs::srv::to_yaml() instead")]]
inline std::string to_yaml(const fanuc_srvs_msgs::srv::ScrewdriverScrew_Request & msg)
{
  return fanuc_srvs_msgs::srv::to_yaml(msg);
}

template<>
inline const char * data_type<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>()
{
  return "fanuc_srvs_msgs::srv::ScrewdriverScrew_Request";
}

template<>
inline const char * name<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>()
{
  return "fanuc_srvs_msgs/srv/ScrewdriverScrew_Request";
}

template<>
struct has_fixed_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace fanuc_srvs_msgs
{

namespace srv
{

inline void to_flow_style_yaml(
  const ScrewdriverScrew_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: success
  {
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ScrewdriverScrew_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: success
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ScrewdriverScrew_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace fanuc_srvs_msgs

namespace rosidl_generator_traits
{

[[deprecated("use fanuc_srvs_msgs::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const fanuc_srvs_msgs::srv::ScrewdriverScrew_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  fanuc_srvs_msgs::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use fanuc_srvs_msgs::srv::to_yaml() instead")]]
inline std::string to_yaml(const fanuc_srvs_msgs::srv::ScrewdriverScrew_Response & msg)
{
  return fanuc_srvs_msgs::srv::to_yaml(msg);
}

template<>
inline const char * data_type<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>()
{
  return "fanuc_srvs_msgs::srv::ScrewdriverScrew_Response";
}

template<>
inline const char * name<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>()
{
  return "fanuc_srvs_msgs/srv/ScrewdriverScrew_Response";
}

template<>
struct has_fixed_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<fanuc_srvs_msgs::srv::ScrewdriverScrew>()
{
  return "fanuc_srvs_msgs::srv::ScrewdriverScrew";
}

template<>
inline const char * name<fanuc_srvs_msgs::srv::ScrewdriverScrew>()
{
  return "fanuc_srvs_msgs/srv/ScrewdriverScrew";
}

template<>
struct has_fixed_size<fanuc_srvs_msgs::srv::ScrewdriverScrew>
  : std::integral_constant<
    bool,
    has_fixed_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>::value &&
    has_fixed_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>::value
  >
{
};

template<>
struct has_bounded_size<fanuc_srvs_msgs::srv::ScrewdriverScrew>
  : std::integral_constant<
    bool,
    has_bounded_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>::value &&
    has_bounded_size<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>::value
  >
{
};

template<>
struct is_service<fanuc_srvs_msgs::srv::ScrewdriverScrew>
  : std::true_type
{
};

template<>
struct is_service_request<fanuc_srvs_msgs::srv::ScrewdriverScrew_Request>
  : std::true_type
{
};

template<>
struct is_service_response<fanuc_srvs_msgs::srv::ScrewdriverScrew_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__SCREWDRIVER_SCREW__TRAITS_HPP_
