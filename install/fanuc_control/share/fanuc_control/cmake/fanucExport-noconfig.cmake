#----------------------------------------------------------------
# Generated CMake target import file.
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "fanuc_control::fanuc" for configuration ""
set_property(TARGET fanuc_control::fanuc APPEND PROPERTY IMPORTED_CONFIGURATIONS NOCONFIG)
set_target_properties(fanuc_control::fanuc PROPERTIES
  IMPORTED_LOCATION_NOCONFIG "${_IMPORT_PREFIX}/lib/libfanuc.so"
  IMPORTED_SONAME_NOCONFIG "libfanuc.so"
  )

list(APPEND _IMPORT_CHECK_TARGETS fanuc_control::fanuc )
list(APPEND _IMPORT_CHECK_FILES_FOR_fanuc_control::fanuc "${_IMPORT_PREFIX}/lib/libfanuc.so" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
