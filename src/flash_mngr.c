#include <string.h>
#include "simulator/debug.h"
#include "flash_mngr.h"

#if defined(FUNFS_DBG_MODE)
    #include "simulator/flash_simu.h"
    static uint16_t _flash_start_address[FLASH_SIZE_TOTAL / 2] __attribute__((aligned(PAGE_SIZE)));
    static uint32_t _flash_end_address = (uint32_t)_flash_start_address + FLASH_SIZE_TOTAL;
#else
    #include "stm32f103c8t6/flash_stm32f103.h"
    extern uint32_t _flash_start_address[];
    extern uint32_t _flash_end_address[];
#endif /* FUNFS_DBG_MODE */

static uint16_t page_ram[PAGE_SIZE / 2];

/**Page-aligned first address.
 * This solution resembles a real hardware: usually we use a first available page after
 * the main sections (.text, .data, .bss, etc.). */
static uint32_t nvm_begin = 0x00;

/** Upper bound of the NVM. */
static uint32_t nvm_end = 0x00;

/** Available NVM memory after each allocation */
static int32_t available_memory = 0x00;


uint32_t
mm_get_start_address(void)
{
    return nvm_begin;
}

uint32_t
mm_get_available_memory(void)
{
    return available_memory;
}

void
mm_set_nvm_boundaries(ValidityArea* va)
{
#if defined(FUNFS_DBG_MODE)
    memset((uint8_t *)_flash_start_address, 0xFF, FLASH_SIZE_TOTAL);
#endif /* FUNFS_DBG_MODE */

    nvm_begin = (uint32_t)_flash_start_address;
    nvm_end   = (uint32_t)_flash_end_address;
    
    // initially available memory
    available_memory = nvm_end - nvm_begin;
    va->sblk_offset  = nvm_begin + sizeof(block_t);

    DBG_PRINT_VARG(
        "flash size:               %d bytes\n"
        "page  size:               %d bytes\n"
        "pages total:              %d bytes\n"
        "transaction buffer size:  %d bytes\n"

        "flash   start address:    0x%08x\n"
        "program start address:    0x%08x\n"
        "flash   upper bound:      0x%08x\n",
        FLASH_SIZE_TOTAL, PAGE_SIZE, PAGES_TOTAL, sizeof(page_ram),
        (uint32_t)_flash_start_address, nvm_begin, nvm_end
    )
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
            if (mm_write(blk_off, size) != okay) {
                break;
            }
            blk_off += 4;
            
            // Reuse '_offset' to store the offset to the payload of the previous block.
            payload_offset = (uint32_t)previous + sizeof(block_t);

            // updating the four LSB of the 'current->prev' field
            if (mm_write(blk_off, (uint16_t)(payload_offset & 0x0000FFFF)) != okay) {
                break;
            }
            blk_off += 2;
            
            // updating the four MSB of the 'current->prev' field
            if (mm_write(blk_off, (uint16_t)(payload_offset >> 16)) != okay) {
                break;
            }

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
            if ((uint32_t)current + size >= nvm_end) {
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
    
        if (offset < nvm_begin || offset >= nvm_end) {
            result = err_write_illegal_address;
            break;
        }
        
        #if defined(FUNFS_DBG_MODE)
            if (simu_write(offset, half_word, nvm_begin) != 0x00) {
                result = err_write;
            }
        #else
            if (hw_write(offset, half_word, nvm_begin) != HAL_OK) {
                result = err_write;
            }
        #endif /* FUNFS_DBG_MODE */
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

        if (offset < nvm_begin || offset >= nvm_end) {
            break;
        }
        #if defined(FUNFS_DBG_MODE)
            result = simu_read(offset, byte, nvm_begin);
        #else
            result = hw_read(offset, byte, nvm_begin);
        #endif /* FUNFS_DBG_MODE */
    } while (0);

    return result;
}

static mm_Result
clear_page(uint32_t offset)
{
    mm_Result result = okay;
    
    do {
        if (offset < nvm_begin || offset >= nvm_end) {
            break;
        }

        // check whether the offset is page aligned
        if ((offset & (PAGE_SIZE - 1)) != 0x00) {
            break;
        }

        #if defined(FUNFS_DBG_MODE)
            result = simu_erase_page(offset, nvm_begin, PAGE_SIZE);
        #else
            result = hw_erase_page(offset, nvm_begin, PAGE_SIZE);
        #endif /* FUNFS_DBG_MODE */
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
rewrite_next_page(const uint32_t page_begin, const uint32_t data_start_addr, uint8_t *data, uint32_t len)
{
    mm_Result result = okay;
    uint8_t byte = 0;
    uint8_t *page_u8 = (uint8_t *)page_ram;

    memset((uint8_t *)page_ram, 0xFF, PAGE_SIZE);

    do {
        // 1. copy all data from flash to ram
        for (uint32_t i = 0; i < PAGE_SIZE; ++i) {
            if ((result = mm_read(page_begin + i, &byte)) != okay) {
                break;
            }

            page_u8[i] = byte;
        }

        if (result != okay) {
            break;
        }

        // 2. update fields in RAM
        for (uint32_t src = 0, dst = (data_start_addr - page_begin); src < len; src++, dst++) {
            page_u8[dst] = data[src];
        }

        // 3. clear page
        if ((result = clear_page(page_begin)) != okay) {
            break;
        }

        // 4. update entire page
        for (uint32_t src = 0, dst = 0; dst < PAGE_SIZE; ++src, dst += 2) {
            if ((result = mm_write(page_begin + dst, page_ram[src])) != okay) {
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
mm_rewrite_page(uint32_t page_begin, uint32_t data_start_addr, uint8_t *data, uint32_t len)
{
    mm_Result result = okay;
    uint8_t *data_ptr = data;
    uint32_t portion = 0;

    do {
        portion = PAGE_CEIL(page_begin + 1) - data_start_addr;
        if (len < portion) { // remaining bytes are less than page size
            portion = len;
        }

        rewrite_next_page(page_begin, data_start_addr, data_ptr, portion);
        page_begin = PAGE_CEIL(page_begin + 1);
        data_start_addr += portion;
        data_ptr += portion;

    } while (len -= portion);

    return result;
}

mm_Result
mm_mass_erase(void)
{
    mm_Result res = okay;
    for (uint32_t page = nvm_begin; page < nvm_end; page += PAGE_SIZE) {
        res = clear_page(page);
        if (res != okay) {
            break;
        }
    }
    return res;
}
