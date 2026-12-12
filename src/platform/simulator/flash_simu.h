#ifndef FUNFS_FLASH_EMU_H
#define FUNFS_FLASH_EMU_H

#include <stdint.h>

uint8_t simu_write(uint32_t offset, uint16_t half_word, uint32_t nvm_begin);
uint8_t simu_read(uint32_t offset, uint8_t *byte, uint32_t nvm_begin);
uint8_t simu_erase_page(uint32_t offset, uint32_t nvm_begin, uint32_t page_size);

#endif /* FUNFS_FLASH_EMU_H */