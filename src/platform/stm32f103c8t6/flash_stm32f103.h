#ifndef FUNFS_FLASH_STM32F103
#define FUNFS_FLASH_STM32F103

#include <stdint.h>
#include "iso7816.h"
#include "stm32f1xx_hal.h"

#ifndef PAGE_SIZE
    #define PAGE_SIZE 1024
#endif
#ifndef PAGES_TOTAL
    #define PAGES_TOTAL 64
#endif

#ifndef ITABLE_MEMORY_OCCUPATION_IN_PERCENTS
    #define ITABLE_MEMORY_OCCUPATION_IN_PERCENTS 10
#endif

#define FLASH_SIZE_TOTAL (PAGES_TOTAL * PAGE_SIZE)
#define INODE_TABLE_SIZE ((FLASH_SIZE_TOTAL * ITABLE_MEMORY_OCCUPATION_IN_PERCENTS) / 100)

#define HWORD_CEIL(expr) (((expr) + 0x01) & 0xFFFFFFFE)                 // word = 2 bytes
#define WORD_CEIL(expr)  (((expr) + 0x03) & 0xFFFFFFFC)                  // word = 4 bytes
#define HEX_CEIL(expr)   (((expr) + 0x0F) & 0xFFFFFFF0)                   // hex = 16 bytes
#define PAGE_CEIL(expr)  (((expr) + (PAGE_SIZE - 1)) & ~(PAGE_SIZE - 1)) // page = 1024 bytes

#define PAGE_ALIGN(expr) ((expr) & ~(PAGE_SIZE - 1))

typedef enum
{
    okay,
    err_read,
    err_write,
    err_write_offset_address,
    err_write_illegal_address,
    err_write_busy_cell,
    err_flash_unlock,
    err_flash_lock,
    err_inode_table_full,
    err_page_erase
} mm_Result;

/** Flash Memory block */
typedef struct
{
    uint16_t size;
    uint32_t prev;
} block_t;

void mm_set_nvm_boundaries(ValidityArea* va);
uint32_t mm_allocate(uint16_t size);

mm_Result mm_write(uint32_t offset, uint16_t half_word);
mm_Result mm_read(uint32_t offset, uint8_t *byte);

mm_Result mm_rewrite_page(uint32_t start_page, uint32_t data_start_addr, uint8_t *data, uint32_t len);
mm_Result mm_mass_erase(void);

uint32_t mm_get_available_memory(void);
uint32_t mm_get_start_address(void);

#endif /* FUNFS_FLASH_STM32F103 */