add_library(${FUNFS_SRC}
	iso7816_apdu.c
	iso7816_cmd.c
	iso7816_helpers.c
)

target_include_directories(${FUNFS_SRC}
	PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}
	PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/platform
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Core/Inc
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/CMSIS/Device/ST/STM32F1xx/Include
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/CMSIS/Include
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/STM32F1xx_HAL_Driver/Inc
    PUBLIC ${PROJECT_SOURCE_DIR}/src/platform/stm32f103c8t6/Drivers/STM32F1xx_HAL_Driver/Inc/Legacy
)