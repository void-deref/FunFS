#ifndef FLASH_STORAGE_H
#define FLASH_STORAGE_H

#include "stm32f1xx_hal.h"
#include <stddef.h>
#include <stdint.h>

#define FLASH_STORAGE_START       0x0800F800UL
#define FLASH_STORAGE_PAGE_SIZE   1024UL
#define FLASH_STORAGE_PAGE_COUNT  2UL
#define FLASH_STORAGE_END         (FLASH_STORAGE_START + \
                                   FLASH_STORAGE_PAGE_SIZE * FLASH_STORAGE_PAGE_COUNT)

/* Чтение произвольного количества байтов по произвольному адресу. */
HAL_StatusTypeDef FlashStorage_Read(uint32_t address, void *data, size_t length);

/*
 * Запись: адрес и длина должны быть кратны двум.
 * Исходный буфер должен находиться в RAM и не меняться во время записи.
 * Полуслово должно быть стёрто (0xFFFF) либо уже равно записываемому значению.
 */
HAL_StatusTypeDef FlashStorage_Write(uint32_t address, const void *data, size_t length);

/*
 * Стирание page_count страниц, начиная с page_address.
 * page_address должен совпадать с началом страницы, page_count — быть не меньше 1.
 */
HAL_StatusTypeDef FlashStorage_ErasePages(uint32_t page_address, uint32_t page_count);

#endif