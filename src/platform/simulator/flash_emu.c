#include <signal.h>
#include "flash_emu.h"

static uint16_t page_ram[PAGE_SIZE / 2];
static uint16_t flash_emu[FLASH_SIZE_TOTAL / 2]; // __attribute__((aligned(PAGE_SIZE)));

/**Page-aligned first address.
 * This solution resembles a real hardware: usually we use a first available page after
 * the main sections (.text, .data, .bss, etc.). */
static uint32_t nvm_begin = 0x00;

/** Upper bound of the NVM. */
static uint32_t nvm_end = 0x00;

/** Available NVM memory after each allocation */
static int32_t available_memory = 0x00;

uint16_t *
mm_get_flash_emu(void)
{
    return flash_emu;
}

// static void
// mm_update_available_memory(int32_t size)
// {
//     // Calculate the exact physical footprint of the block in memory
//     uint32_t abs_size = (size > 0) ? (uint32_t)size : (uint32_t)(-size);
//     uint32_t block_footprint = HEX_CEIL(abs_size + 1) + sizeof(block_t);

//     if (size > 0) {
//         // Positive size: freeing memory -> increase available space
//         available_memory += block_footprint;
//     } else {
//         // Negative size: allocating memory -> decrease available space
//         available_memory -= block_footprint;
//     }
// }

uint32_t
mm_get_available_memory(void)
{
    return available_memory;
}

/**
 * 
 */
void
mm_set_nvm_boundaries(ValidityArea* va)
{
    memset((uint8_t *)flash_emu, 0xFF, FLASH_SIZE_TOTAL);
    nvm_begin = PAGE_CEIL((uint32_t)flash_emu);
    nvm_end   = (uint32_t)flash_emu + FLASH_SIZE_TOTAL;

    // initially available memory
    available_memory = FLASH_SIZE_TOTAL - (nvm_begin - (uint32_t)flash_emu);
    va->sblk_offset  = nvm_begin + sizeof(block_t);

    DBG_PRINT_VARG(
        "\n"
        "flash size:               %d bytes\n"
        "page  size:               %d bytes\n"
        "pages total:              %d bytes\n"
        "transaction buffer size:  %d bytes\n"

        "flash   start address:    0x%08x\n"
        "program start address:    0x%08x\n"
        "flash   upper bound:      0x%08x\n\n",
        FLASH_SIZE_TOTAL,
        PAGE_SIZE,
        PAGES_TOTAL,
        sizeof(page_ram),

        (uint32_t)flash_emu,
        nvm_begin,
        nvm_end)
}

/**
 * Allocates a memory block in Flash.
 * Scans Flash sequentially starting from the base offset until a suitable free
 * block is found or he upper bound is reached.
 * 
 * Block layout:
 *     - an 8-byte metadata header:
 *         - 'size': total block size (including metadata);
 *         - 'prev': address (or offset) of the previous block;
 *     - payload: contiguous bytes allocated for user data.
 * 
 * NOTES:
 *     - the first block's 'prev' field points to itself;
 *     - requested sizes are aligned up to a 16-byte boundary.
 *     - the maximum allocation size is limited to 32 KB.
 */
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
            
            // Reuse 'payload_offset' to store the payload offset of the previous block.
            payload_offset  = (uint32_t)previous + sizeof(block_t);

            // updating the four LSB of the 'current->prev' field
            mm_write(blk_off, (uint16_t)(payload_offset & 0x0000FFFF));
            blk_off += 2;
            
            // updating the four MSB of the 'current->prev' field
            mm_write(blk_off, (uint16_t)(payload_offset >> 16));

            payload_offset    = (uint32_t)current + sizeof(block_t);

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
    mm_Result result = mm_writeErr;
    uint32_t temp = offset;
    uint16_t *ptr = (uint16_t *)nvm_begin;

    do {
        if (offset & 0x00000001) {
            printf("\n\t\t\t****HardFault****\n"
                "Attempt to write at address '%08X' which isn't half-word aligned\n\n",
                offset
            );
            raise(SIGINT);
            break;
        }
    
        if (offset > nvm_end) {
            break;
        }
    
        // address to index conversion
        offset = (offset - nvm_begin) / 2;
    
        if (ptr[offset] != 0xFFFF) {
            printf("\n\t\t\t****HardFault****\n"
                "Attempt to write at address '%08X' (first_page[%d])\nwhich isn't blank and contains '%04X' value\n\n",
                temp, offset, ptr[offset]
            );
            raise(SIGINT);
            break;
        }
        ptr[offset] = half_word;
        result = mm_Ok;

    } while (0);

    return result;
}

mm_Result
mm_read(uint32_t offset, uint8_t *byte)
{
    mm_Result result = mm_readErr;
    uint8_t *ptr = (uint8_t *)nvm_begin;
    
    do {
        if (byte == NULL) {
            break;
        }

        *byte = 0;
        if (offset > nvm_end) {
            break;
        }
        // address to index conversion
        offset = (offset - nvm_begin);

        *byte = ptr[offset];
        result = mm_Ok;
    } while (0);

    return result;
}

static mm_Result
clear_page(uint32_t address)
{
    mm_Result result = mm_pageEraseErr;
    uint16_t *ptr = (uint16_t *)nvm_begin;

    do {
        if (address >= nvm_end) {
            break;
        }
        
        // check whether the address is page aligned
        if ((address & (PAGE_SIZE - 1)) != 0x00) {
            break;
        }

        // address to index conversion
        address = (address - nvm_begin) / 2;
    
        for (uint16_t i = 0; i < PAGE_SIZE / 2; ++i) {
            ptr[address + i] = 0xFFFF;
        }
        result = mm_Ok;
    } while (0);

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
    mm_Result result = mm_Ok;
    uint8_t byte = 0;
    uint8_t *page_u8 = (uint8_t *)page_ram;

    memset((uint8_t *)page_ram, 0xFF, PAGE_SIZE);

    do {
        // 1. copy all data from flash to ram
        for (uint32_t i = 0; i < PAGE_SIZE; ++i) {
            if ((result = mm_read(page_addr + i, &byte)) != mm_Ok) {
                break;
            }

            page_u8[i] = byte;
        }

        if (result != mm_Ok) {
            break;
        }

        // 2. update fields in RAM
        for (uint32_t src = 0, dst = (data_addr - page_addr); src < len; src++, dst++) {
            page_u8[dst] = data[src];
        }

        // 3. clear page
        if ((result = clear_page(page_addr)) != mm_Ok) {
            break;
        }

        // 4. update entire page
        for (uint32_t src = 0, dst = 0; dst < PAGE_SIZE; ++src, dst += 2) {
            if ((result = mm_write(page_addr + dst, page_ram[src])) != mm_Ok) {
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
    mm_Result result = mm_Ok;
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
