
#include "flash_simu.h"

uint8_t
simu_write(uint32_t offset, uint16_t half_word, uint32_t nvm_begin)
{
    uint8_t result = 0x01;
    uint16_t *ptr = (uint16_t *)nvm_begin;

    do {
        // address to index conversion
        offset = (offset - nvm_begin) / 2;
    
        if (ptr[offset] != 0xFFFF) {
            break;
        }
        ptr[offset] = half_word;
        result = 0x00;
    } while (0);

    return result;
}

uint8_t
simu_read(uint32_t offset, uint8_t *byte, uint32_t nvm_begin)
{
    uint8_t result = 0x01;
    uint8_t *ptr = (uint8_t *)nvm_begin;
    
    do {
        // address to index conversion
        offset = (offset - nvm_begin);

        *byte = ptr[offset];
        result = 0x00;
    } while (0);

    return result;
}

uint8_t
simu_erase_page(uint32_t offset, uint32_t nvm_begin, uint32_t page_size)
{
    uint8_t result = 0x01;
    uint16_t *ptr  = (uint16_t *)nvm_begin;

    do {
        // address to index conversion
        offset = (offset - nvm_begin) / 2;
    
        for (uint16_t i = 0; i < page_size / 2; ++i) {
            ptr[offset + i] = 0xFFFF;
        }
        result = 0x00;
    } while (0);

    return result;
}