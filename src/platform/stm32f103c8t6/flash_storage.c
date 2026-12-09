#include "flash_storage.h"
#include <string.h>

static int FlashStorage_IsRangeValid(uint32_t address, size_t length)
{
    if (address < FLASH_STORAGE_START || address > FLASH_STORAGE_END)
    {
        return 0;
    }

    return length <= (size_t)(FLASH_STORAGE_END - address);
}

static uint16_t FlashStorage_LoadHalfword(const uint8_t *data)
{
    return (uint16_t)((uint16_t)data[0] | ((uint16_t)data[1] << 8));
}

static uint16_t FlashStorage_ReadHalfword(uint32_t address)
{
    return *(const volatile uint16_t *)(uintptr_t)address;
}

static HAL_StatusTypeDef FlashStorage_LockAndReturn(HAL_StatusTypeDef status)
{
    HAL_StatusTypeDef lock_status = HAL_FLASH_Lock();

    return (status == HAL_OK) ? lock_status : status;
}

HAL_StatusTypeDef FlashStorage_Read(uint32_t address, void *data, size_t length)
{
    if (!FlashStorage_IsRangeValid(address, length))
    {
        return HAL_ERROR;
    }

    if (length == 0U)
    {
        return HAL_OK;
    }

    if (data == NULL)
    {
        return HAL_ERROR;
    }

    memcpy(data, (const void *)(uintptr_t)address, length);
    return HAL_OK;
}

HAL_StatusTypeDef FlashStorage_Write(uint32_t address, const void *data, size_t length)
{
    const uint8_t *bytes = (const uint8_t *)data;
    HAL_StatusTypeDef status;

    if ((address & 1U) != 0U || (length & 1U) != 0U ||
        !FlashStorage_IsRangeValid(address, length))
    {
        return HAL_ERROR;
    }

    if (length == 0U)
    {
        return HAL_OK;
    }

    if (data == NULL)
    {
        return HAL_ERROR;
    }

    /* Проверяем весь диапазон до записи первого полуслова. */
    for (size_t offset = 0U; offset < length; offset += 2U)
    {
        uint32_t current_address = address + (uint32_t)offset;
        uint16_t current = FlashStorage_ReadHalfword(current_address);
        uint16_t desired = FlashStorage_LoadHalfword(&bytes[offset]);

        if (current != UINT16_MAX && current != desired)
        {
            return HAL_ERROR;
        }
    }

    status = HAL_FLASH_Unlock();
    if (status != HAL_OK)
    {
        return status;
    }

    for (size_t offset = 0U; offset < length; offset += 2U)
    {
        uint32_t current_address = address + (uint32_t)offset;
        uint16_t desired = FlashStorage_LoadHalfword(&bytes[offset]);

        if (FlashStorage_ReadHalfword(current_address) == desired)
        {
            continue;
        }

        status = HAL_FLASH_Program(FLASH_TYPEPROGRAM_HALFWORD,
                                   current_address,
                                   desired);
        if (status != HAL_OK)
        {
            break;
        }

        if (FlashStorage_ReadHalfword(current_address) != desired)
        {
            status = HAL_ERROR;
            break;
        }
    }

    return FlashStorage_LockAndReturn(status);
}

HAL_StatusTypeDef FlashStorage_ErasePages(uint32_t page_address, uint32_t page_count)
{
    FLASH_EraseInitTypeDef erase = {0};
    uint32_t page_error;
    HAL_StatusTypeDef status;

    if (page_address < FLASH_STORAGE_START || page_address >= FLASH_STORAGE_END)
    {
        return HAL_ERROR;
    }

    if (((page_address - FLASH_STORAGE_START) % FLASH_STORAGE_PAGE_SIZE) != 0U ||
        page_count == 0U ||
        page_count > (FLASH_STORAGE_END - page_address) / FLASH_STORAGE_PAGE_SIZE)
    {
        return HAL_ERROR;
    }

    erase.TypeErase = FLASH_TYPEERASE_PAGES;
    erase.PageAddress = page_address;
    erase.NbPages = page_count;

    status = HAL_FLASH_Unlock();
    if (status != HAL_OK)
    {
        return status;
    }

    status = HAL_FLASHEx_Erase(&erase, &page_error);
    return FlashStorage_LockAndReturn(status);
}