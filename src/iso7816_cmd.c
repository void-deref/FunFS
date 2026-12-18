#include "flash_mngr.h"
#include "iso7816.h"
#include "iso7816_apdu.h"
#include "iso7816_helpers.h"
#include "simulator/debug.h"
#include "iso7816_se.h"

static ValidityArea va;
// static PIN global_pin;
static SE se;

ISO_SW
iso_initialize(void)
{
    ISO_SW result = SW_MEMORY_FAILURE;
    do {
        memset((uint8_t*)&va, 0x00, sizeof(ValidityArea));

        mm_set_nvm_boundaries(&va);
        
        // Read the 'Super Block' and find out whether the file system is already initialized.
        if ((result = hlp_read_data(va.sblk_offset, (uint8_t*)&va.sblk, sizeof(SuperBlock))) != SW_OK) {
            break;
        }

        // IF: the file system is already initialized, then just set the MF as the current folder and bail out.
        if (va.sblk.magic == 0xCAFEBABE) {
            hlp_va_set_current_df(&va, FID_MASTER_FILE, 0x00); // Set the MF as the current dir
            hlp_va_set_parent_df( &va, 0x00,0x00); // The master file hasn't parent dir.
            hlp_va_set_current_ef(&va, FID_RESERVED_1, FID_RESERVED_1); // At startup there is no currently selected EF.
            
            result = hlp_read_data(va.sblk.se_offset, (uint8_t*)&se, sizeof(SE));
            break;
        }

        // OTHERWISE: this is the very first run: no MF, no file system, no nothing.

        result = SW_MEMORY_FAILURE;
        // allocate space for the SuperBlock
        if ((va.sblk_offset = mm_allocate(sizeof(SuperBlock))) == 0) {
            break;
        }

        // allocate requested amount of flash memory for the Inodes table.
        if ((va.sblk.inodes_offset = mm_allocate(INODE_TABLE_SIZE)) == 0) {
            break;
        }
        
        // allocate memory for the SE entity
        if ((va.sblk.se_offset = mm_allocate(sizeof(SE))) == 0) {
            break;
        }
        
        memset((uint8_t*)&se, 0xFF, sizeof(SE));
        va.sblk.magic           = 0xCAFEBABE;
        va.sblk.inodes_count    = 0x00;
        va.sblk.inodes_capacity = INODE_TABLE_SIZE / sizeof(INode);
        result = hlp_write_data(va.sblk_offset, (uint8_t*)&va.sblk, sizeof(SuperBlock));
            
    } while (0);

    DBG_PRINT_VARG(
        "VA size:             %d bytes\n"
        "Inode size:          %d bytes\n"
        "Max entries in DF:   %d FileIDs\n\n",
        sizeof(ValidityArea),
        sizeof(INode),
        sizeof(FolderData) / sizeof(FileID) - 1
    )
    DBG_PRINT_VARG(
        "Super Block size:    %d bytes\n"
        "Super Block offset:  0x%04x\n"
        "Inodes total:        %d INodes\n"
        "Inodes table offset: 0x%04x\n"
        "available memory:    %d bytes\n\n",
        sizeof(SuperBlock),
        va.sblk_offset,
        va.sblk.inodes_capacity,
        va.sblk.inodes_offset,
        DBG_GET_AVAIL_MEMORY()
        
    )

    return result;
}

ISO_SW
iso_create_file(Apdu* apdu)
{
    ISO_SW result = SW_OK;
    INode inode;

    INode* inode_array = (INode*)va.sblk.inodes_offset;
    INode* curr_df     = (INode*)&inode_array[va.curr_DF.iNode];
    FolderData* curr_df_data = (FolderData*)curr_df->data;

    do {
        if (apdu->header.p1 != 0x00 || apdu->header.p2 != 0x00) {
            result = SW_INCORRECT_P1P2;
            break;
        }

        result = SW_MEMORY_FULL;
        // we cant't create more than 'inodes_capacity' files.
        if (va.sblk.inodes_count >= va.sblk.inodes_capacity) {
            break;
        }

        // check that current folder has enough room to allocate for a file to be created
        if (((uint32_t)curr_df_data != 0xFFFFFFFF) && (curr_df_data->children_count >= DF_CHILDREN_LIST_LEN)) {
            break;
        }

        memset((uint8_t*)&inode, 0x00, sizeof(INode));
        
        if ((result = hlp_parse_params(&inode, apdu)) != SW_OK) {
            break;
        }
        
        if ((result = hlp_check_fid(&inode, curr_df_data, &va)) != SW_OK) {
            break;
        }

        if ((result = hlp_check_params(&inode)) != SW_OK) {
            break;
        }

        if ((result = hlp_allocate_data_block(&va, &inode)) != SW_OK) {
            break;
        }

        if ((result = hlp_store_inode(&va, &inode)) != SW_OK) {
            break;
        }

        DBG_PRINT_SUPERBLOCK(&va)
        DBG_PRINT_INODE(&inode)
    } while (0);
    
    DBG_PRINT_VARG("available memory: %d\n", DBG_GET_AVAIL_MEMORY());

    return result;
}

static ISO_SW
iso_select_by_name(const uint16_t fid)
{
    ISO_SW result = SW_UNKNOWN;

    INode* inode_array = (INode*)va.sblk.inodes_offset;
    INode* curr_df     = (INode*)&inode_array[va.curr_DF.iNode];

    do {
        hlp_va_set_current_ef(&va, FID_RESERVED_1, FID_RESERVED_1);
        // special case: MF always present and is always accessible from any folder
        if (fid == FID_MASTER_FILE) {
            result = SW_OK;
            hlp_va_set_current_df(&va, FID_MASTER_FILE, 0x00);
            hlp_va_set_parent_df(&va, 0x00, 0x00);
            break;
        }

        uint32_t count = 0;
        // get the 'count' of files in current folder.
        if ((result = hlp_read_data((uint32_t)&df_children_count(curr_df), (uint8_t*)&count,  sizeof(uint32_t))) != SW_OK) {
            break;
        }

        FileID next;
        uint32_t i;

        for (i = 0; i < count; ++i) {
            // read from current DF's payload region an info about subsequent child. 
            if ((result = hlp_read_data((uint32_t)&df_get_children_list(curr_df)[i], (uint8_t*)&next, sizeof(FileID))) != SW_OK) {
                break;
            }

            if (fid == next.fid) {
                curr_df = (INode*)&inode_array[next.iNode];

                // If the file we have found isn't of type DF, then leave the current folder as the current one,
                // update the 'current file' field of VA and return.
                if (curr_df->desc[0] != ft_DF) {
                    hlp_va_set_current_ef(&va, next.fid, next.iNode);
                    break;
                }

                // Otherwise, update the 'parent DF/child DF' values.
                uint16_t parent_idx = df_get_children_list(curr_df)[1].iNode;
                uint16_t parent_fid = df_get_children_list(curr_df)[1].fid;

                hlp_va_set_parent_df(&va, parent_fid, parent_idx); // Current dir becomes 'parent'
                hlp_va_set_current_df(&va, next.fid, next.iNode);  // the one we're looking for becomes 'current'
                break;
            }
        }

        if (result != SW_OK) {
            break;
        }

        if (i >= count) {
            result = SW_FILE_NOT_FOUND;
            break;
        }
        result = SW_OK;
    } while (0);

    DBG_PRINT_VA(&va);

    return result;
}

static ISO_SW
iso_select_by_path(uint8_t* cdata, uint16_t cdata_len)
{
    ISO_SW   result = SW_FILE_NOT_FOUND;
    uint16_t fid;

    do {
        fid = hlp_get_short(cdata);
        if ((result = iso_select_by_name(fid)) != SW_OK) {
            break;
        }

        cdata += 2;
    } while (cdata_len -= 2);
    
    return result;
}

ISO_SW
iso_select(Apdu* apdu)
{
    uint8_t* cdata     = &apdu->buffer[APDU_OFFSET_CDATA];
    uint16_t cdata_len = apdu->header.len;
    ISO_SW result      = SW_OK;

    do {
        if ((cdata_len % 2) != 0x00) {
            result = SW_WRONG_LENGTH;
            break;
        }
        if (apdu->header.p1 == 0x00) {
            result = iso_select_by_name(hlp_get_short(cdata));
        } else if (apdu->header.p1 == 0x08) {
            result = iso_select_by_path(cdata, cdata_len);
        } else {
            result = SW_INCORRECT_P1P2;
        }
    } while (0);

    return result;
}


ISO_SW
lcs_handing(Apdu* apdu)
{
    ISO_SW result = SW_OK;
    uint8_t ins   = apdu->header.ins;
    LCS lcs       = lcs_initialized;
    
    INode* inode_array = NULL;
    INode* curr_file   = NULL;

    do {
        if (apdu->header.p1 != 0x00 || apdu->header.p2 != 0x00) {
            result = SW_INCORRECT_P1P2;
            break;
        }

        // having 0xFFFF value for curr_EF.iNode means that currently selected file is of type DF 
        uint16_t inode = (va.curr_EF.iNode == FID_RESERVED_1) ? va.curr_DF.iNode : va.curr_EF.iNode;

        inode_array = (INode*)va.sblk.inodes_offset;         
        curr_file   = (INode*)&inode_array[inode];

        if ((result = hlp_security_check(curr_file, ins, &se)) != SW_OK) {
            break;
        }
        switch (ins) {
            case APDU_INS_ACTIVATE:   lcs = lcs_activated;   break;
            case APDU_INS_DEACTIVATE: lcs = lcs_deactivated; break;
            case APDU_INS_TERMINATE:  lcs = lcs_terminated;  break;
        }
        
        hlp_write_data((uint32_t)&inode_array[inode].lcs, (uint8_t*)&lcs, 1);
        
    } while (0);

    return result;
}

ISO_SW
iso_read_binary(Apdu* apdu)
{
    uint16_t data_len = apdu->header.len;
    ISO_SW   result = SW_OK;
    uint32_t offset   = (((uint16_t)apdu->header.p1 << 8) | ((uint16_t)apdu->header.p2 & 0x00FF));
    
    INode* inode_array = (INode*)va.sblk.inodes_offset;
    INode* curr_ef     = (INode*)&inode_array[va.curr_EF.iNode];

    do {
        if (curr_ef->desc[0] != ft_EF) {
            result = SW_CMD_INCOMPATIBLE_WITH_FILE_STRUCT;
            break;
        }

        if (offset > curr_ef->size || (offset == curr_ef->size && data_len > 0)) {
            result = SW_INCORRECT_P1P2;
            break;
        }

        if (offset + data_len > curr_ef->size) {
            result = SW_WRONG_LENGTH;
            break;
        }
        if ((result = hlp_security_check(curr_ef, APDU_INS_READ_BINARY, &se)) != SW_OK) {
            break;
        }
        result = hlp_read_data(curr_ef->data + offset, apdu->buffer, data_len);
        apdu->resp_len = data_len;
    } while (0);

    return result;
}

ISO_SW
iso_write_binary(Apdu* apdu)
{
    ISO_SW result     = SW_OK;
    uint8_t* data     = &apdu->buffer[APDU_OFFSET_CDATA];
    uint16_t data_len = apdu->header.len;
    uint32_t offset   = (((uint16_t)apdu->header.p1 << 8) | ((uint16_t)apdu->header.p2 & 0x00FF));
    
    INode* inode_array = (INode*)va.sblk.inodes_offset;
    INode* curr_ef   = (INode*)&inode_array[va.curr_EF.iNode];
    
    
    do {
        if (curr_ef->desc[0] != ft_EF) {
            result = SW_CMD_INCOMPATIBLE_WITH_FILE_STRUCT;
            break;
        }
        if (offset + data_len > curr_ef->size) {
            result = SW_MEMORY_FULL; // или SW_END_OF_FILE (0x6282)
            break;
        }
        if ((result = hlp_security_check(curr_ef, APDU_INS_WRITE_BINARY, &se)) != SW_OK) {
            break;
        }

        result = hlp_write_data(curr_ef->data + offset, data, data_len);
    } while (0);

    return result;
}

ISO_SW
iso_change_reference_data(Apdu* apdu)
{
    ISO_SW sw = SW_OK;

    do {
        if ((apdu->header.p1 != 0x00) && (apdu->header.p1 != 0x01)) {
            sw = SW_INCORRECT_P1P2;
            break;
        }

        if (apdu->header.p1 == 0x00) { // updating PIN
            if ((sw = pin_verify(&se.pin, apdu)) == SW_OK) {
                if ((sw = pin_set(&se.pin, apdu)) == SW_INCORRECT_PARAMS_IN_CDATA) {
                    break;
                }
            }
            if (hlp_write_data(va.sblk.se_offset, (uint8_t *)&se, sizeof(SE)) != SW_OK) {
                sw = SW_MEMORY_FAILURE;
            }
        } else { // PIN not set at all, setting it for the first time

            if (se.pin.state != PIN_STATE_NOT_SET) {
                sw = SW_CONDITION_OF_USE_NOT_SATISFIED;
                break;
            }
            if ((sw = pin_set(&se.pin, apdu)) == SW_INCORRECT_PARAMS_IN_CDATA) {
                break;
            }
            
            sw = hlp_write_data(va.sblk.se_offset, (uint8_t*)&se.pin, sizeof(SE));
        }
    } while (0);
    return sw;
}

ISO_SW
iso_verify(Apdu* apdu)
{
    ISO_SW sw = SW_OK;

    do {
        if ((apdu->header.p1 != 0x00) && (apdu->header.p1 != 0xFF)) {
            sw = SW_INCORRECT_P1P2;
            break;
        }

        if (apdu->header.p1 == 0x00) {
            if ((sw = pin_verify(&se.pin, apdu)) == SW_OK) {
                break;
            }
            if (hlp_write_data(va.sblk.se_offset, (uint8_t *)&se, sizeof(SE)) != SW_OK) {
                sw = SW_MEMORY_FAILURE;
            }
        } else {
            sw = pin_reset(&se.pin);
        }
    } while (0);
    return sw;
}

ISO_SW
prop_reset_card(void)
{
    ISO_SW result = SW_MEMORY_FAILURE;
    do {
        if (mm_mass_erase() != okay) {
            break;
        }
        result = iso_initialize();
    } while (0);

    return result;
}

ISO_SW
prop_get_available_memory(Apdu* apdu)
{
    uint32_t avaialble = mm_get_available_memory();
    apdu->buffer[0] = (uint8_t)(avaialble >> 8);
    apdu->buffer[1] = (uint8_t)(avaialble >> 0);
    apdu->resp_len = 2;
    return SW_OK;
}