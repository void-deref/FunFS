#ifndef FUNFS_ISO7816_APDU_H
#define FUNFS_ISO7816_APDU_H

#include <stdint.h>
#include <string.h>

#include "iso7816.h"

#define APDU_OFFSET_CDATA 5
#define APDU_BUFFER_LEN   5 + 255	// header + data

#define APDU_INS_VERIFY       0x20
#define APDU_INS_CHANGE_REFERENCE_DATA 0x24
#define APDU_INS_CREATE_FILE  0xE0
#define APDU_INS_DELETE_FILE  0xE4
#define APDU_INS_SELECT       0xA4
#define APDU_INS_ACTIVATE     0x44
#define APDU_INS_DEACTIVATE   0x04
#define APDU_INS_TERMINATE    0xFE
#define APDU_INS_READ_BINARY  0xB0
#define APDU_INS_WRITE_BINARY 0xD0
#define APDU_INS_UPDATE_BINARY 0xD6
#define APDU_INS_PROP_RESET_CARD 0xF0
#define APDU_INS_PROP_AVAIABLE_MEMORY 0xF2

typedef struct {
	uint8_t cla;
	uint8_t ins;
	uint8_t p1;
	uint8_t p2;
	uint8_t len;
} Header;

typedef struct {
	union
	{
		Header header;
		uint8_t buffer[APDU_BUFFER_LEN];
	};
	uint16_t resp_len;
} Apdu;

ISO_SW apdu_process(Apdu* apdu);
int16_t apdu_receive_cdata(Apdu* apdu);
void apdu_send_rdata(uint8_t* rdata, uint16_t len, ISO_SW sw);

#endif /* FUNFS_ISO7816_APDU_H */