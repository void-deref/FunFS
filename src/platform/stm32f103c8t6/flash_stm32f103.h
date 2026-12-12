#ifndef FUNFS_FLASH_STM32F103_H
#define FUNFS_FLASH_STM32F103_H

// #include <stdint.h>
#include "stm32f1xx_hal.h"

HAL_StatusTypeDef hw_write(uint32_t offset, uint16_t half_word, uint32_t nvm_begin);
HAL_StatusTypeDef hw_read(uint32_t offset, uint8_t *byte, uint32_t nvm_begin);
HAL_StatusTypeDef hw_erase_page(uint32_t offset, uint32_t nvm_begin, uint32_t page_size);

#endif /* FUNFS_FLASH_STM32F103_H */