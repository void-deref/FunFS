#include "iso7816_helpers.h"
#include "flash_mngr.h"
#include <string.h>

#define assert_eq(curr, expt, status_word) \
    if (curr != expt) {           \
        sw = sw;              \
        break;                    \
    } 

#define assert_leq(curr, expt, status_word) \
    if (curr > expt) {             \
        sw = sw;               \
        break;                     \
    }

#define advance(expr) \
    (expr += len)


uint16_t
hlp_get_short(uint8_t* buff)
{
    return (((uint16_t)buff[0] << 8) | ((uint16_t)buff[1] & 0xFF));
}

void
hlp_va_set_parent_df(ValidityArea* va, uint16_t fid, uint16_t node)
{
    va->parent_dir.fid   = fid;
    va->parent_dir.iNode = node;
}

void
hlp_va_set_current_df(ValidityArea* va, uint16_t fid, uint16_t node)
{
    va->curr_DF.fid   = fid;
    va->curr_DF.iNode = node;
}

void
hlp_va_set_current_ef(ValidityArea* va, uint16_t fid, uint16_t node)
{
    va->curr_EF.fid   = fid;
    va->curr_EF.iNode = node;
}

ISO_SW
hlp_read_data(uint32_t offset, uint8_t* data, uint32_t len)
{
    // DBG_PRINT_VARG("hlp_read_data(offset: %04X)\n", offset)

    ISO_SW sw = SW_OK;
    uint8_t byte  = 0;

    for (uint32_t i = 0; i < len; ++i) {

        if (mm_read(offset + i, &byte) != okay) {
            sw = SW_MEMORY_FAILURE;
            break;
        }

        data[i] = byte;

    }

    return sw;
}

ISO_SW
hlp_write_data(uint32_t offset, uint8_t* data, uint32_t len)
{
    // DBG_PRINT_VARG("hlp_write_data(offset: %04X)\n", offset)
    ISO_SW sw     = SW_OK;

    do {
        uint8_t byte = 0;
        
        // 1. check if an area we're about to write into is clear or not
        for (uint32_t i = 0; i < len; ++i) {
            if (mm_read(offset + i, &byte) != okay) {
                sw = SW_MEMORY_FAILURE;
                break;
            }

            if (byte != 0xFF) {
                break;
            }
        }

        if (sw != SW_OK) {
            break;
        }

        // 2.1. If even a byte isn't clear, then call mm_rewrite_page()
        if (byte != 0xFF) {
            uint32_t page_begin = PAGE_ALIGN(offset);
            if (mm_rewrite_page(page_begin, offset, data, len) != okay) {
                sw = SW_MEMORY_FAILURE;
                break;
            }

        // 2.2. else - just write data starting from the given offset.
        } else {
            uint16_t half_word = 0x00;
            uint8_t data_tail  = len & 0x01;
            len &= 0xFE; // only even number is allowed because
                        // writing is performed on a half-word basis

            for (uint32_t i = 0; i < len; i += 2) {
                half_word |= (uint16_t)data[i    ] & 0x00FF;
                half_word |= (uint16_t)data[i + 1] << 8;

                if (mm_write(offset + i, half_word) != okay) {
                    sw = SW_MEMORY_FAILURE;
                    break;
                }

                half_word = 0;
            }

            // Do we have a last byte to be written? I.e. is the number of bytes to be written is odd?
            if (data_tail) {
                half_word = (0xFF00 | ((uint16_t)data[len] & 0x00FF));

                if (mm_write(offset + len, half_word) != okay) {
                    sw = SW_MEMORY_FAILURE;
                }
            }
        }
    } while (0);

    return sw;
}

static ISO_SW
check_df(INode* inode)
{
    ISO_SW sw = SW_INCORRECT_PARAMS_IN_CDATA;

    do {
        if (inode->size != 0x00) {
            break;
        }
        /* 0 : descriptor, always 0x38 (see ISO 7816-4, clause 7.4.5, table 11)
        */
        if (inode->desc[5] != 1) { // the length of descriptor string must be 1 bytes
            break;
        }

        if (inode->sfi != 0x00) {
            break;
        }

        sw = SW_OK;
    } while (0);

    return sw;
}

static ISO_SW
check_ef(INode* inode)
{
    ISO_SW sw = SW_INCORRECT_PARAMS_IN_CDATA;

    do {
        if (inode->size == 0x00) {
            break;
        }
        /* 0 : descriptor, always 0x01 (see ISO 7816-4, clause 7.4.5, table 11)
        * 1 : data coding byte (RFU, meaningless)
        */
        if (inode->desc[5] != 2) { // the length of descriptor string must be 2 bytes
            break;
        }

        if (inode->sfi == 0x00) {
            inode->sfi = inode->fid & 0x01F;
        }

        sw = SW_OK;
    } while (0);

    return sw;
}

static ISO_SW
check_lf(INode* inode)
{
    ISO_SW sw = SW_INCORRECT_PARAMS_IN_CDATA;
    
    do {
        if (inode->size != 0x00) {
            break;
        }
        /* 0   : descriptor, always 0x04 (see ISO 7816-4, clause 7.4.5, table 11)
        * 1   : data coding byte (RFU, meaningless)
        * 2-3 : max record size (up to 32 KB)
        * 4   : number of records (up to 255) 
        */
        if (inode->desc[5] != 5) { // the length of descriptor string must be 2 bytes
            break;
        }

        if (inode->sfi == 0x00) {
            inode->sfi = inode->fid & 0x01F;
        }

        sw = SW_OK;
    } while (0);

    return sw;
}

ISO_SW
hlp_check_params(INode* inode)
{
    ISO_SW sw = SW_INCORRECT_PARAMS_IN_CDATA;

    do {
        switch (inode->desc[0]) {
            case ft_EF: sw = check_ef(inode); break;
            case ft_LF: sw = check_lf(inode); break;
            case ft_DF: sw = check_df(inode); break;
        }
    } while (0);

    return sw;
}

ISO_SW
hlp_check_fid(INode* inode, FolderData* folder_data, ValidityArea* va)
{
    ISO_SW sw = SW_OK;

    do {
        if (inode->fid == FID_RESERVED_1 || inode->fid == FID_RESERVED_2 || inode->fid == FID_RESERVED_3) {
            sw = SW_WRONG_FID;
            break;
        }

        // the first file must be of type MF.
        if ((va->sblk.inodes_count != 0x00) && (inode->fid == FID_MASTER_FILE)) {
            sw = SW_WRONG_FID;
            break;
        }

        // at the FS initialization stage there is no DFs at all.
        if ((uint32_t)folder_data == 0xFFFFFFFF) {
            break;
        }
        // starting from the '.' (i.e. current folder) go through the
        // list of children to figure out whether there is a file with the
        // same FID.
        uint32_t curr         = 0;
        uint32_t total        = folder_data->children_count;
        FileID* children_list = folder_data->children_list;
        for (curr = 1; curr < total; ++curr) {
            if (inode->fid == children_list[curr].fid) {
                sw = (inode->desc[0] == ft_DF) ? SW_DF_ALREADY_EXISTS : SW_EF_ALREADY_EXISTS;
                break;
            }
        }
    } while (0);
    return sw;
}

static ISO_SW
parse_security_attributes(INode* node, uint8_t* data, uint32_t data_len)
{
    ISO_SW sw = SW_PROPRIETARY_FORMAT_NOT_SUPPORTED;
    SACompact* input = (SACompact*)data;

    do {
        if (input->amb.df.is_prop) {
            break;
        }

        node->sacf.amb.df = input->amb.df;

        for (int8_t src = 0, dst = 0, shift = 6; src < data_len - 1; ++dst, --shift) {
            uint8_t has_scb = (data[0] & (1 << shift));
            if (has_scb) {
                node->sacf.scb_list[dst] = input->scb_list[src];
                ++src;
            }
        }

        sw = SW_OK;
    } while (0);

    return sw;
}

ISO_SW
hlp_parse_params(INode* inode, Apdu* apdu)
{
    ISO_SW sw = SW_OK;
    uint8_t* curr = &apdu->buffer[APDU_OFFSET_CDATA];;
    uint8_t* end  = curr + apdu->header.len;

    // 1. parse input string
    do {
        uint8_t tag = *curr++;
        uint8_t len = *curr++;

        if (tag != 0x62 || (len + 2 != apdu->header.len)) {
            sw = SW_INCORRECT_PARAMS_IN_CDATA;
            break;
        }
        
        while (curr < end) {
            tag = *curr++;
            len = *curr++;
            switch (tag) {
                case 0x80: { // File size (for EFs only)
                    assert_eq(len, 2, SW_INCORRECT_PARAMS_IN_CDATA);
                    inode->size = hlp_get_short(curr);
                    advance(curr);
                } break;
                case 0x82: { // file descriptor (DF, EF or LF)
                    assert_leq(len, 5, SW_INCORRECT_PARAMS_IN_CDATA);
                    memcpy(&inode->desc, curr, len);
                    inode->desc[5] = len;
                    advance(curr);
                } break;
                case 0x83: { // file ID (e.g. 3F00, 0101, etc.)
                    assert_eq(len, 2, SW_INCORRECT_PARAMS_IN_CDATA);
                    inode->fid = hlp_get_short(curr);
                    advance(curr);
                } break;
                case 0x84: { // application AID (for DFs only)
                    assert_leq(len, 16, SW_INCORRECT_PARAMS_IN_CDATA);
                    memcpy(&inode->aid, curr, len);
                    advance(curr);
                } break;
                case 0x88: { // short file ID (for files only)
                    assert_eq(len, 1, SW_INCORRECT_PARAMS_IN_CDATA);
                    inode->sfi = *curr;
                    advance(curr);
                } break;
                case 0x8A: { // Life cycle stage
                    assert_eq(len, 1, SW_INCORRECT_PARAMS_IN_CDATA);
                    inode->lcs = *curr;
                    advance(curr);
                } break;
                case 0x8C: {  // security attributes in compact format
                    assert_leq(len, 8, SW_INCORRECT_PARAMS_IN_CDATA);
                    sw = parse_security_attributes(inode, curr, len);
                    advance(curr);
                } break;
                case 0x8D: { // the FID of associated securiy environment (for DFs only)
                    assert_eq(len, 2, SW_INCORRECT_PARAMS_IN_CDATA);
                    inode->se = hlp_get_short(curr);
                    advance(curr);
                } break;
                default: {
                    sw = SW_INCORRECT_PARAMS_IN_CDATA;
                } break;
            }

            if (sw != SW_OK)
                break;
        }

    } while (0);

    return sw;
}


static ISO_SW
data_block_for_df(ValidityArea* va, INode* new_df_node)
{
    ISO_SW sw = SW_OK;

    do {
        // The size of DF is defined at compilation stage
        new_df_node->size = sizeof(FolderData);
        // allocate a data block for the newly created DF
        if ((new_df_node->data = mm_allocate(new_df_node->size)) == 0x00) {
            sw = SW_MEMORY_FULL;
            break;
        }

        // MIND THE SEQUENCE! firstable update the parent, and only after current.
        hlp_va_set_parent_df(va, va->curr_DF.fid, va->curr_DF.iNode); // Current dir becomes 'parent'
        hlp_va_set_current_df(va, new_df_node->fid, va->sblk.inodes_count);  // New one becomes 'current'
        
        // In each newly created dir, the first two records goes for itself and its parent
        uint32_t count = 0;

        
        if ((sw = hlp_write_data((uint32_t)&df_get_children_list(new_df_node)[count++], (uint8_t*)&va->curr_DF, sizeof(FileID))) != SW_OK) {
            break;
        }
        if ((sw = hlp_write_data((uint32_t)&df_get_children_list(new_df_node)[count++], (uint8_t*)&va->parent_dir,  sizeof(FileID))) != SW_OK) {
            break;
        }

        sw = hlp_write_data((uint32_t)&df_children_count(new_df_node), (uint8_t*)&count,  sizeof(uint32_t));

    } while (0);

    return sw;
}

static ISO_SW
data_block_for_ef(ValidityArea* va, INode* new_ef_node)
{
    ISO_SW sw = SW_OK;
    do {
        // allocate a data block for the newly created DF
        if ((new_ef_node->data = mm_allocate(new_ef_node->size)) == 0x00) {
            sw = SW_MEMORY_FULL;
            break;
        }

        hlp_va_set_current_ef(va, new_ef_node->fid, va->sblk.inodes_count);
    } while (0);

    return sw;
}


/** Adds to the FolderData::entries array an entry about newly created file */
static ISO_SW
add_record_to_parent(ValidityArea* va, INode* current)
{
    ISO_SW sw = SW_OK;

    // choose the parent depending on file type to be created:
    // If we're about to create an EF, then we should start updating the 'size' field from current folder.
    // Otherwise we need to proceed from parent folder.
    uint16_t idx        = (current->desc[0] == ft_DF) ? va->parent_dir.iNode : va->curr_DF.iNode;
    INode* inode_array  = (INode*)va->sblk.inodes_offset;
    INode* curr_df      = (INode*)&inode_array[idx];
    FolderData* folder_data = (FolderData*)curr_df->data;
    do {
        uint32_t count = 0;
        
        // get the 'count' of parent folder. It will be used as an index into 'entries' array
        count = folder_data->children_count;
        FileID new_record = {.iNode = va->sblk.inodes_count, .fid = current->fid};
        // In the current DF's metadata block we need to write a record about a newly created file.
        if ((sw = hlp_write_data(
                (uint32_t)&folder_data->children_list[count++],
                (uint8_t*)&new_record, sizeof(FileID))) != SW_OK) {
            break;
        }
        
        // update the 'count' of parent folder.
        if ((sw = hlp_write_data(
                (uint32_t)&folder_data->children_count,
                (uint8_t*)&count, sizeof(uint32_t))) != SW_OK) {
            break;
        }

    } while (0);

    return sw;
}

/** traverse the path from this DF right to the MF,
 * increasing the inode->size value of each parent folder. */
static ISO_SW
update_parent_size(ValidityArea* va, INode* current)
{
    ISO_SW sw = SW_OK;
    INode* inode_array = (INode*)va->sblk.inodes_offset;
    uint16_t idx = va->parent_dir.iNode;
    uint16_t fid = va->parent_dir.fid;

    do {
        INode* parent = (INode*)&inode_array[idx];
        if (parent->desc[0] != ft_DF) {
            break;
        }
        // add the size of newly create folder to the size of subsequent parent folder.
        uint16_t updated_size = parent->size + current->size;
        if ((sw = hlp_write_data((uint32_t)&inode_array[idx].size, (uint8_t*)&updated_size, sizeof(uint16_t))) != SW_OK) {
            break;
        }

        // get the inode index of subsequent parent.
        idx = df_get_children_list(parent)[1].iNode;
        fid = df_get_children_list(parent)[1].fid;

    } while (fid != 0x00); // fid=FFFF means we've reached the end of file hierarchy

    return sw;
}


ISO_SW
hlp_allocate_data_block(ValidityArea* va, INode* inode)
{
    ISO_SW sw = SW_MEMORY_FAILURE;
    FileType type = inode->desc[0];
    
    do {
        if (type == ft_DF) {
            sw = data_block_for_df(va, inode);
        } else if (type == ft_EF) {
            sw = data_block_for_ef(va, inode);
        }

        if (sw != SW_OK)
            break;
        
        // If this is the MF, then there is no parent dir at all. Bail out.
        if (inode->fid == FID_MASTER_FILE) {
            break;
        }
        // update FileID array of its parent
        if ((sw = add_record_to_parent(va, inode)) != SW_OK) {
            break;
        }
        // and update the 'size' field of its parent dirs.
        if ((sw = update_parent_size(va, inode)) != SW_OK) {
            break;
        }
        sw = SW_OK;
    } while (0);

    return sw;
}

ISO_SW
hlp_store_inode(ValidityArea* va, INode* inode)
{
    ISO_SW sw = SW_OK;

    do {
        INode* inode_array = (INode*)va->sblk.inodes_offset;
        // store the newly created INode in INode table
        if ((sw = hlp_write_data((uint32_t)&inode_array[va->sblk.inodes_count], (uint8_t*)inode, sizeof(INode))) != SW_OK) {
            break;
        }

        // update the number of Inodes in INode table
        va->sblk.inodes_count++;

        // store the updated state of SuperBlock
        if ((sw = hlp_write_data(va->sblk_offset, (uint8_t*)&va->sblk, sizeof(SuperBlock))) != SW_OK) {
            break;
        }

    } while (0);

    return sw;
}

/**
 * Maps a current command to the offset in SACompact.SCB list.
 */
static uint8_t
map_cmd_to_amb(uint8_t cmd_type)
{
    uint8_t offset = 0;
    switch (cmd_type) {
        case APDU_INS_DELETE_FILE:   offset++;
        case APDU_INS_TERMINATE:     offset++;
        case APDU_INS_ACTIVATE:      offset++;
        case APDU_INS_DEACTIVATE:    offset++;
        case APDU_INS_WRITE_BINARY:  offset++;
        case APDU_INS_UPDATE_BINARY: offset++;
        case APDU_INS_READ_BINARY:
        default:
            return offset;
    }
}

static uint8_t
parse_scb(SCB scb, SE* se)
{
    int8_t res = 0;

    if (scb.pin && se->pin.state != PIN_STATE_VERIFIED) {
        res -= 1;
    }

    if (scb.ext_auth) {

    }

    if (scb.sm_mode) {

    }

    return res;
}

ISO_SW
hlp_security_check(INode* curr_file, uint8_t cmd_type, SE* se)
{
    ISO_SW sw = SW_OK;
    LCS lcs = curr_file->lcs;

    switch(lcs) {
        case lcs_activated: {
            switch (cmd_type) {
                case APDU_INS_CREATE_FILE: {

                } break;
                
                case APDU_INS_ACTIVATE: {
                    // The 'ACTIVATE' bit isn't set, thus there is no restrictions on operation.
                    if (curr_file->sacf.amb.ef.activate == 0x00) {
                        break;
                    }
                    sw = SW_SECURITY_STATUS_NOT_SATISFIED;
                } break;
                case APDU_INS_DEACTIVATE: {
                    // The 'DEACTIVATE' bit isn't set, thus there is no restrictions on operation.
                    if (curr_file->sacf.amb.ef.deactivate == 0x00) {
                        break;
                    }
                    uint8_t offset = map_cmd_to_amb(cmd_type);
                    SCB scb = curr_file->sacf.scb_list[offset];

                    if (parse_scb(scb, se) != 0x00) {
                        sw = SW_SECURITY_STATUS_NOT_SATISFIED;
                    }
                } break;
                case APDU_INS_TERMINATE: {
                    // The 'TERMINATE' bit isn't set, thus there is no restrictions on operation.
                    if (curr_file->sacf.amb.ef.deactivate == 0x00) {
                        break;
                    }
                    sw = SW_SECURITY_STATUS_NOT_SATISFIED;
                } break;
                case APDU_INS_READ_BINARY: {
                    // The 'READ BINARY' bit isn't set, thus there is no restrictions on read access.
                    if (curr_file->sacf.amb.ef.read == 0x00) {
                        break;
                    }
                    sw = SW_SECURITY_STATUS_NOT_SATISFIED;
                } break;
                case APDU_INS_WRITE_BINARY: {
                    // The 'READ BINARY' bit isn't set, thus there is no restrictions on write access.
                    if (curr_file->sacf.amb.ef.write == 0x00) {
                        break;
                    }
                    sw = SW_SECURITY_STATUS_NOT_SATISFIED;
                } break;
            }
        } break;
        case lcs_initialized: {
            sw = SW_OK;
        } break;
        case lcs_deactivated: {
            sw = SW_CONDITION_OF_USE_NOT_SATISFIED;
        } break;
        case lcs_terminated: {
            sw = SW_FUNCTION_NOT_SUPPORTED;
        }
        default: sw = SW_DATA_NOT_USABLE;
    }

    return sw;
}