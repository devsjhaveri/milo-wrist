# Generated Cmake Pico project file

cmake_minimum_required(VERSION 3.13)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Initialise pico_sdk from installed location
# (note this can come from environment, CMake cache etc)

# == DO NOT EDIT THE FOLLOWING LINES for the Raspberry Pi Pico VS Code Extension to work ==
if(WIN32)
    set(USERHOME $ENV{USERPROFILE})
else()
    set(USERHOME $ENV{HOME})
endif()
set(sdkVersion 2.2.0)
set(toolchainVersion 14_2_Rel1)
set(picotoolVersion 2.2.0-a4)
set(picoVscode ${USERHOME}/.pico-sdk/cmake/pico-vscode.cmake)
if (EXISTS ${picoVscode})
    include(${picoVscode})
endif()
# ====================================================================================
set(PICO_BOARD pico2 CACHE STRING "Board type")

# Pull in Raspberry Pi Pico SDK (must be before project)
include(pico_sdk_import.cmake)

project(milo-wrist-399 C CXX ASM)

# Initialise the Raspberry Pi Pico SDK
pico_sdk_init()

# Add executable. Default name is the project name, version 0.1

add_executable(milo-wrist-399 milo-wrist-399.c drv8833.c stepper.c limits.c)

pico_set_program_name(milo-wrist-399 "milo-wrist-399")
pico_set_program_version(milo-wrist-399 "0.1")

# Modify the below lines to enable/disable output over UART/USB
pico_enable_stdio_uart(milo-wrist-399 0)
pico_enable_stdio_usb(milo-wrist-399 1)

# Add the standard library to the build
target_link_libraries(milo-wrist-399
        pico_stdlib
        hardware_pwm
        hardware_gpio)

# Add the standard include files to the build
target_include_directories(milo-wrist-399 PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}
)

pico_add_extra_outputs(milo-wrist-399)

