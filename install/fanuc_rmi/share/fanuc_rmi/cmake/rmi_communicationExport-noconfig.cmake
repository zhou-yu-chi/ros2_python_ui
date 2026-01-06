#----------------------------------------------------------------
# Generated CMake target import file.
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "fanuc_rmi::rmi_communication" for configuration ""
set_property(TARGET fanuc_rmi::rmi_communication APPEND PROPERTY IMPORTED_CONFIGURATIONS NOCONFIG)
set_target_properties(fanuc_rmi::rmi_communication PROPERTIES
  IMPORTED_LOCATION_NOCONFIG "${_IMPORT_PREFIX}/lib/librmi_communication.so"
  IMPORTED_SONAME_NOCONFIG "librmi_communication.so"
  )

list(APPEND _IMPORT_CHECK_TARGETS fanuc_rmi::rmi_communication )
list(APPEND _IMPORT_CHECK_FILES_FOR_fanuc_rmi::rmi_communication "${_IMPORT_PREFIX}/lib/librmi_communication.so" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
