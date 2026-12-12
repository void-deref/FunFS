cmake_minimum_required(VERSION 3.25)
project(FunFS VERSION 0.2)

option(DEBUG_MODE "Apply debugging flags" OFF)

if(DEBUG_MODE)
    set(FUNFS_PLATFORM_SIMU "FunFS_simu")
    set(FUNFS_EXEC "FunFS")

    enable_language(C)
    
    set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -O0 -g")
    if(WIN32)
        # Windows-specific runtime linking aimed to make .exe file run withiout external DLL dependencies
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -static")
    else()
        set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fsanitize=address -fno-omit-frame-pointer -m32")
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -fsanitize=address -static-libasan -m32")
    endif()
    add_compile_definitions(
        "PAGE_SIZE=1024"
        "PAGES_TOTAL=64"
        "ITABLE_MEMORY_OCCUPATION_IN_PERCENTS=10"
        # any folder occupies two records for 'parent' (..) and 'current' (.) folder records,
        # thus we add another two records so user can create excactly up to 20 files.
        "DF_CHILDREN_LIST_LEN=22"

        "FUNFS_DBG_MODE"
    )

    set(FUNFS_SRC "FunFS_src")
    add_subdirectory(src)
    add_subdirectory(src/platform/simulator)

    add_executable(${FUNFS_EXEC}
        main.c
    )

    target_include_directories(${FUNFS_EXEC}
        PUBLIC ${PROJECT_SOURCE_DIR}/src
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform
    )
    target_link_libraries(${FUNFS_EXEC}
        PUBLIC ${FUNFS_SRC}
        PUBLIC ${FUNFS_PLATFORM_SIMU}
    )
else()
    set(FUNFS_PLATFORM_STM32 "FunFS_stm32f103")
    set(FUNFS_EXEC "FunFS")

    enable_language(ASM C)

    add_compile_definitions(
        "PAGE_SIZE=1024"
        "PAGES_TOTAL=64"
        "ITABLE_MEMORY_OCCUPATION_IN_PERCENTS=10"
        # any folder occupies two records for 'parent' (..) and 'current' (.) folder records,
        # thus we add another two records so user can create excactly up to 20 files.
        "DF_CHILDREN_LIST_LEN=22"

        "USE_HAL_DRIVER"
        "STM32F103xB"
    )

    set(FUNFS_SRC "FunFS_src")

    add_compile_options(
        -Wall
        -Wno-format
        -O0
        -std=c17
        -g
        -mcpu=cortex-m3
        -fdata-sections -ffunction-sections
    )

    add_link_options(
        -mcpu=cortex-m3
        -mthumb
        "LINKER:--gc-sections"	# used in conjunction with '-fdata-sections -ffunction-sections'
        "LINKER:-T,${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/STM32F103xx_FLASH.ld"
        "LINKER:-Map=${FUNFS_EXEC}.map"
    )

    add_subdirectory(src)
    add_subdirectory(src/platform/stm32f103c8t6)

    add_executable(${FUNFS_EXEC}.elf
        ${PROJECT_SOURCE_DIR}/main.c
        ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/startup_stm32f103xb.s
    )

    
    target_include_directories(${FUNFS_EXEC}.elf
        PUBLIC ${PROJECT_SOURCE_DIR}/src
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Core/Inc
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/CMSIS/Device/ST/STM32F1xx/Include
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/CMSIS/Include
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/STM32F1xx_HAL_Driver/Inc
        PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/STM32F1xx_HAL_Driver/Inc/Legacy
    )

    target_link_libraries(${FUNFS_EXEC}.elf
        PUBLIC ${FUNFS_SRC}
        PUBLIC ${FUNFS_PLATFORM_STM32}
    )

    add_custom_command(TARGET ${FUNFS_EXEC}.elf
        POST_BUILD
        COMMAND ${OBJCOPY} -O binary ${FUNFS_EXEC}.elf ${PROJECT_SOURCE_DIR}/build/${FUNFS_EXEC}.bin
        BYPRODUCTS ${FUNFS_EXEC}.bin
    )

    add_custom_command(TARGET ${FUNFS_EXEC}.elf
        POST_BUILD
        COMMAND ${OBJCOPY} -O ihex ${FUNFS_EXEC}.elf ${FUNFS_EXEC}.hex
        BYPRODUCTS ${FUNFS_EXEC}.hex
    )

    add_custom_command(TARGET ${FUNFS_EXEC}.elf
        POST_BUILD
        COMMAND ${SIZE} ${FUNFS_EXEC}.elf
    )
endif()

