cmake_minimum_required(VERSION 3.25)
project(FunFS VERSION 0.1 LANGUAGES C)

set(FUNFS_SRC           "FunFS_src")
set(FUNFS_PLATFORM_SIMU "FunFS_platfrom_simu")

if(WIN32)
    set(FUNFS_EXEC      "FunFS")
else()
    set(FUNFS_EXEC      "FunFS_exe")
endif()

#-------------------------- Choose required options

option(DEBUG_MODE "Apply debugging flags" YES)
add_compile_definitions(
	"ITABLE_MEMORY_OCCUPATION_IN_PERCENTS=10"
    # any folder occupies two records for 'parent' (..) and 'current' (.) folder records,
    # thus we add another two records so user can create excactly up to 20 files.
	"DF_CHILDREN_LIST_LEN=22"
)

#-------------------------- Compiler and linker flags
if (DEBUG_MODE)
    add_compile_definitions(
        "PAGE_SIZE=1024"
        "PAGES_TOTAL=64"
    )
    set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -O0 -g")
    if(NOT WIN32)
        set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fsanitize=address -fno-omit-frame-pointer -m32")
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -fsanitize=address -static-libasan -m32")
    else()
        # Windows-specific runtime linking aimed to make .exe file run withiout external DLL dependencies
        set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -static")
    endif()
    add_compile_definitions("FUNFS_DBG_MODE")
else()
	# stm32f103
endif()


#-------------------------- Subdirectories and targets
add_subdirectory(src)
add_subdirectory(src/platform/simulator)

add_executable(${FUNFS_EXEC}
	main.c
	# src/tests_main.c
)

target_link_libraries(${FUNFS_EXEC}
	PUBLIC FunFS_src
	PUBLIC FunFS_platfrom_simu
)

# linking Winsock2 (Windows-specific)
# if(WIN32)
#     target_link_libraries(${FUNFS_EXEC} PRIVATE ws2_32)
# endif()

target_include_directories(${FUNFS_EXEC}
	PUBLIC ${PROJECT_SOURCE_DIR}/src
	PUBLIC ${PROJECT_SOURCE_DIR}/src/platform
)