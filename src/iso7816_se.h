#ifndef FUNFS_ISO7816_SE_H
#define FUNFS_ISO7816_SE_H

#include <stdint.h>

#define PIN_STATE_NOT_SET      0xff
#define PIN_STATE_BLOCKED      0xde
#define PIN_STATE_NOT_VERIFIED 0x5a
#define PIN_STATE_VERIFIED     0xa5
#define PIN_BUFFER_LENGTH      0x08

typedef struct {
    uint8_t state;
    int8_t  attempts;
    uint8_t len;
    uint8_t buffer[PIN_BUFFER_LENGTH];
} PIN;

ISO_SW pin_set(PIN* pin, Apdu* apdu);
ISO_SW pin_verify(PIN* pin, Apdu* apdu);
ISO_SW pin_reset(PIN* pin);
ISO_SW pin_unblock(PIN* pin);

/** Security Environment */
typedef struct {
    PIN pin;
} SE;

#endif /* FUNFS_ISO7816_SE_H */