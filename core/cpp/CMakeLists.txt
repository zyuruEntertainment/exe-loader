add_library(exeloader_core SHARED
    src/system_detector.cpp
    src/executable_info.cpp
    src/process_monitor.cpp
)

target_include_directories(exeloader_core PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

set_target_properties(exeloader_core PROPERTIES
    OUTPUT_NAME "exeloader_core"
    VERSION 0.1.0
    SOVERSION 0)