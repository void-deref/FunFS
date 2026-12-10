add_library(${FUNFS_PLATFORM_SIMU}
	${CMAKE_CURRENT_SOURCE_DIR}/debug.c
	${CMAKE_CURRENT_SOURCE_DIR}/udp_communication.c
    ${CMAKE_CURRENT_SOURCE_DIR}/flash_simu.c
)

target_include_directories(${FUNFS_PLATFORM_SIMU}
	PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}
	PUBLIC ${PROJECT_SOURCE_DIR}/src
)

if(WIN32)
    target_link_libraries(${FUNFS_PLATFORM_SIMU} PUBLIC ws2_32)
endif()