#ifndef FUNFS_ISO7816_CMD_H
#define FUNFS_ISO7816_CMD_H

#include <stdint.h>
#include "iso7816.h"
#include "iso7816_apdu.h"

ISO_SW iso_initialize(void);

ISO_SW iso_create_file(Apdu* apdu);
ISO_SW iso_select(Apdu* apdu);
ISO_SW lcs_handing(Apdu* apdu);
ISO_SW iso_read_binary(Apdu* apdu);
ISO_SW iso_write_binary(Apdu* apdu);
ISO_SW iso_change_reference_data(Apdu* apdu);
ISO_SW iso_verify(Apdu* apdu);
ISO_SW prop_reset_card(void);
ISO_SW prop_get_available_memory(Apdu* apdu);

#endif /* FUNFS_ISO7816_CMD_H */