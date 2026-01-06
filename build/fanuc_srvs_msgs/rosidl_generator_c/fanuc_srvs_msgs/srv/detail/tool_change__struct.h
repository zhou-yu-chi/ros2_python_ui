// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from fanuc_srvs_msgs:srv/ToolChange.idl
// generated code does not contain a copyright notice

#ifndef FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_H_
#define FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/ToolChange in the package fanuc_srvs_msgs.
typedef struct fanuc_srvs_msgs__srv__ToolChange_Request
{
  int64_t position_id;
  bool get;
} fanuc_srvs_msgs__srv__ToolChange_Request;

// Struct for a sequence of fanuc_srvs_msgs__srv__ToolChange_Request.
typedef struct fanuc_srvs_msgs__srv__ToolChange_Request__Sequence
{
  fanuc_srvs_msgs__srv__ToolChange_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} fanuc_srvs_msgs__srv__ToolChange_Request__Sequence;


// Constants defined in the message

/// Struct defined in srv/ToolChange in the package fanuc_srvs_msgs.
typedef struct fanuc_srvs_msgs__srv__ToolChange_Response
{
  bool success;
} fanuc_srvs_msgs__srv__ToolChange_Response;

// Struct for a sequence of fanuc_srvs_msgs__srv__ToolChange_Response.
typedef struct fanuc_srvs_msgs__srv__ToolChange_Response__Sequence
{
  fanuc_srvs_msgs__srv__ToolChange_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} fanuc_srvs_msgs__srv__ToolChange_Response__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // FANUC_SRVS_MSGS__SRV__DETAIL__TOOL_CHANGE__STRUCT_H_
