# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_lrmate200id7l_moveit_config_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED lrmate200id7l_moveit_config_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(lrmate200id7l_moveit_config_FOUND FALSE)
  elseif(NOT lrmate200id7l_moveit_config_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(lrmate200id7l_moveit_config_FOUND FALSE)
  endif()
  return()
endif()
set(_lrmate200id7l_moveit_config_CONFIG_INCLUDED TRUE)

# output package information
if(NOT lrmate200id7l_moveit_config_FIND_QUIETLY)
  message(STATUS "Found lrmate200id7l_moveit_config: 0.3.0 (${lrmate200id7l_moveit_config_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'lrmate200id7l_moveit_config' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT ${lrmate200id7l_moveit_config_DEPRECATED_QUIET})
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(lrmate200id7l_moveit_config_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${lrmate200id7l_moveit_config_DIR}/${_extra}")
endforeach()
