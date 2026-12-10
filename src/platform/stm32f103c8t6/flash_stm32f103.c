#include "flash_stm32f103.h"
#include <string.h>

static uint16_t page_ram[PAGE_SIZE / 2];
extern uint32_t _flash_start_address[];
extern uint32_t _flash_end_address[];
/**Page-aligned first address.
 * This solution resembles a real hardware: usually we use a first available page after
 * the main sections (.text, .data, .bss, etc.). */
static uint32_t* nvm_begin = 0x00;

/** Upper bound of the NVM. */
static uint32_t* nvm_end = 0x00;

/** Available NVM memory after each allocation */
static int32_t available_memory = 0x00;


uint32_t*
mm_get_start_address(void)
{
    return _flash_start_address;
}

uint32_t
mm_get_available_memory(void)
{
    return available_memory;
}

void
mm_set_nvm_boundaries(ValidityArea* va)
{
    nvm_begin = (uint32_t*)PAGE_CEIL((uint32_t)_flash_start_address);
    nvm_end   = _flash_end_address;
    
    // initially available memory
    available_memory = (uint32_t)nvm_end - (uint32_t)nvm_begin;
    va->sblk_offset  = (uint32_t)nvm_begin + sizeof(block_t);
}

uint32_t
mm_allocate(uint16_t size)
{
    size = WORD_CEIL(size);
    block_t* current  = (block_t *)nvm_begin;
    block_t* previous = (block_t *)nvm_begin;
    uint32_t blk_off  = 0x00;
    uint32_t payload_offset = 0x00;
    do {
        if (current->size == 0xFFFF) { // the block is empty

            // get the offset of the newly found block.
            blk_off = (uint32_t)current;

            // updating the 'current->size' field
            mm_write(blk_off, size);
            blk_off += 4;
            
            // Reuse 'payload_offset' to store the offset to the payload of the previous block.
            payload_offset = (uint32_t)previous + sizeof(block_t);

            // updating the four LSB of the 'current->prev' field
            mm_write(blk_off, (uint16_t)(payload_offset & 0x0000FFFF));
            blk_off += 2;
            
            // updating the four MSB of the 'current->prev' field
            mm_write(blk_off, (uint16_t)(payload_offset >> 16));

            payload_offset = (uint32_t)current + sizeof(block_t);

            /*
             * Memory allocation isn't just about providing the requested number of bytes.
             * If a user requests, say, 15 bytes of memory, the actual consumption
             * is as follows:
             *     - 16 bytes for word alignment (15 bytes are rounded up to 16);
             *     - 8 bytes for metadata;
             *     - up to 16 bytes for alignment padding.
             * This means the actual memory footprint ranges from 24 to 40 bytes.
             */
            available_memory -= HEX_CEIL(size + sizeof(block_t));
            break;
        } else { // look for another block
            // Track the current block as 'previous' for the 'if' branch once a free block is found.
            previous = current;
            // shift to the next block
            blk_off = ((uint32_t)current + current->size + sizeof(block_t));
            current = (block_t*)HEX_CEIL(blk_off);

            // Check whether the current address exceeds the Flash limit
            if ((uint32_t)current + size >= (uint32_t)nvm_end) {
                payload_offset = 0x00;
                break;
            }
        }
    } while (1);

    return payload_offset;
}

mm_Result
mm_write(uint32_t offset, uint16_t half_word)
{
    mm_Result result = okay;

    do {
        if (offset & 0x00000001) {
            result = err_write_offset_address;
            break;
        }
    
        if (offset < (uint32_t)nvm_begin || offset >= (uint32_t)nvm_end) {
            result = err_write_illegal_address;
            break;
        }
    
        if (*(uint16_t*)offset != 0xFFFF) {
            result = err_write_busy_cell;
            break;
        }

        if (HAL_FLASH_Unlock() != HAL_OK) {
            result = err_flash_unlock;
            break;
        }

        if (HAL_FLASH_Program(FLASH_TYPEPROGRAM_HALFWORD, offset, (uint64_t)half_word) != HAL_OK) {
            result = err_write;
            break;
        }

        if (HAL_FLASH_Lock() != HAL_OK) {
            result = err_flash_lock;
            break;
        }
    } while (0);

    return result;
}

mm_Result
mm_read(uint32_t offset, uint8_t *byte)
{
    mm_Result result = err_read;

    do {
        if (byte == NULL) {
            break;
        }

        if (offset < (uint32_t)nvm_begin || offset >= (uint32_t)nvm_end) {
            break;
        }
        *byte = *(uint8_t*)offset;
        result = okay;
    } while (0);

    return result;
}

static mm_Result
clear_page(uint32_t offset)
{
    mm_Result result = okay;
    FLASH_EraseInitTypeDef erase = {0};
    uint32_t page_error;

    erase.TypeErase = FLASH_TYPEERASE_PAGES;
    erase.PageAddress = offset;
    erase.NbPages = 1;

    do {
        if (HAL_FLASH_Unlock() != HAL_OK) {
            result = err_flash_unlock;
            break;
        }

        if (HAL_FLASHEx_Erase(&erase, &page_error)) {
            result = err_page_erase;
            break;
        }
        if (HAL_FLASH_Lock() != HAL_OK) {
            result = err_flash_lock;
            break;
        }
    } while(0);

    return result;
}

/**
 * Updates a data field in a given page.
 * Because we can only write into 'cleared' memory, and clearing encompases
 * the whole page, this function copies the given page into RAM buffer, makes
 * updates at the given offset and then writes updated page into the flash.
 * Targeted page in flash is cleared beforehand, natch.
 */
static mm_Result
rewrite_next_page(const uint32_t page_addr, const uint32_t data_addr, uint8_t *data, uint32_t len)
{
    mm_Result result = okay;
    uint8_t byte = 0;
    uint8_t *page_u8 = (uint8_t *)page_ram;

    memset((uint8_t *)page_ram, 0xFF, PAGE_SIZE);

    do {
        // 1. copy all data from flash to ram
        for (uint32_t i = 0; i < PAGE_SIZE; ++i) {
            if ((result = mm_read(page_addr + i, &byte)) != okay) {
                break;
            }

            page_u8[i] = byte;
        }

        if (result != okay) {
            break;
        }

        // 2. update fields in RAM
        for (uint32_t src = 0, dst = (data_addr - page_addr); src < len; src++, dst++) {
            page_u8[dst] = data[src];
        }

        // 3. clear page
        if ((result = clear_page(page_addr)) != okay) {
            break;
        }

        // 4. update entire page
        for (uint32_t src = 0, dst = 0; dst < PAGE_SIZE; ++src, dst += 2) {
            if ((result = mm_write(page_addr + dst, page_ram[src])) != okay) {
                break;
            }
        }
    } while (0);

    return result;
}

/**
 * Rewrites an entire page.
 * This function is called whenever the 'hlp_write_data()' function encounters a non-FF value.
 * It also handles cases when data spans two or more pages.
 */
mm_Result
mm_rewrite_page(uint32_t start_page, uint32_t data_start_addr, uint8_t *data, uint32_t len)
{
    mm_Result result = okay;
    uint8_t *data_ptr = data;
    uint32_t portion = 0;

    do {
        portion = PAGE_CEIL(start_page + 1) - data_start_addr;
        if (len < portion) { // remaining bytes are less than page size
            portion = len;
        }

        rewrite_next_page(start_page, data_start_addr, data_ptr, portion);
        start_page = PAGE_CEIL(start_page + 1);
        data_start_addr += portion;
        data_ptr += portion;

    } while (len -= portion);

    return result;
}

// HAL_StatusTypeDef FlashStorage_ErasePages(uint32_t page_address, uint32_t page_count)
// {

// #define FLASH_STORAGE_START 0x08000000
// #define FLASH_STORAGE_END   0x08003FFF
// #define FLASH_STORAGE_PAGE_SIZE 1024

//     FLASH_EraseInitTypeDef erase = {0};
//     uint32_t page_error;
//     HAL_StatusTypeDef status;

//     if (page_address < FLASH_STORAGE_START || page_address >= FLASH_STORAGE_END)
//     {
//         return HAL_ERROR;
//     }

//     if (((page_address - FLASH_STORAGE_START) % FLASH_STORAGE_PAGE_SIZE) != 0U ||
//         page_count == 0U ||
//         page_count > (FLASH_STORAGE_END - page_address) / FLASH_STORAGE_PAGE_SIZE)
//     {
//         return HAL_ERROR;
//     }

//     erase.TypeErase = FLASH_TYPEERASE_PAGES;
//     erase.PageAddress = page_address;
//     erase.NbPages = page_count;

//     status = HAL_FLASH_Unlock();
//     if (status != HAL_OK)
//     {
//         return status;
//     }

//     status = HAL_FLASHEx_Erase(&erase, &page_error);
//     return FlashStorage_LockAndReturn(status);
// }


// HAL_StatusTypeDef FlashStorage_Read(uint32_t address, void *data, size_t length)
// {
//     if (!FlashStorage_IsRangeValid(address, length))
//     {
//         return HAL_ERROR;
//     }

//     if (length == 0U)
//     {
//         return HAL_OK;
//     }

//     if (data == NULL)
//     {
//         return HAL_ERROR;
//     }

//     memcpy(data, (const void *)(uintptr_t)address, length);
//     return HAL_OK;
// }

