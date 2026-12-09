#ifndef HAL_APDU_H
#define HAL_APDU_H

typedef HAL_StatusTypeDef (*TransmitFunc)(void);
typedef HAL_StatusTypeDef (*ReceiveFunc) (void);

typedef struct APDU {
    uint8_t      in_data_len;
    uint8_t*     buff;
    TransmitFunc transmit;
    ReceiveFunc  receive;
} APDU;

#define APDU_BUFFER_SIZE  260
#define APDU_CDATA_SIZE   255
#define APDU_OFFSET_CLA   0x00
#define APDU_OFFSET_INS   0x01
#define APDU_OFFSET_P1    0x02
#define APDU_OFFSET_P2    0x03
#define APDU_OFFSET_Lc    0x04
#define APDU_OFFSET_CDATA 0x05

void apdu_init(APDU* apdu);

#endif /* HAL_APDU_H */