#include "flash_stm32f103.h"

HAL_StatusTypeDef
hw_write(uint32_t offset, uint16_t half_word, uint32_t nvm_begin)
{
    HAL_StatusTypeDef result = HAL_ERROR;
    (void)nvm_begin;

    do {
        if (*(uint16_t*)offset != 0xFFFF) {
            break;
        }

        if (HAL_FLASH_Unlock() != HAL_OK) {
            break;
        }

        if (HAL_FLASH_Program(FLASH_TYPEPROGRAM_HALFWORD, offset, (uint64_t)half_word) != HAL_OK) {
            break;
        }

        if (HAL_FLASH_Lock() != HAL_OK) {
            break;
        }

        result = HAL_OK;
    } while (0);

    return result;
}

HAL_StatusTypeDef
hw_read(uint32_t offset, uint8_t *byte, uint32_t nvm_begin)
{
    HAL_StatusTypeDef result = HAL_ERROR;
    (void)nvm_begin;

    do {
        if (byte == NULL) {
            break;
        }

        *byte  = *(uint8_t*)offset;
        result = HAL_OK;
    } while (0);

    return result;
}

HAL_StatusTypeDef
hw_erase_page(uint32_t offset, uint32_t nvm_begin, uint32_t page_size)
{
    HAL_StatusTypeDef result = HAL_ERROR;
    FLASH_EraseInitTypeDef erase = {0};
    uint32_t page_error;
    (void)nvm_begin;
    (void)page_size;

    erase.TypeErase = FLASH_TYPEERASE_PAGES;
    erase.PageAddress = offset;
    erase.NbPages = 1;

    do {
        if (HAL_FLASH_Unlock() != HAL_OK) {
            break;
        }
        if (HAL_FLASHEx_Erase(&erase, &page_error)) {
            break;
        }
        if (HAL_FLASH_Lock() != HAL_OK) {
            break;
        }
        result = HAL_OK;
    } while(0);

    return result;
}

