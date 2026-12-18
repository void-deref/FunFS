#include "iso7816.h"
#include "iso7816_apdu.h"
#include "iso7816_se.h"


ISO_SW
pin_set(PIN* pin, Apdu* apdu)
{
    ISO_SW sw = SW_INCORRECT_PARAMS_IN_CDATA;
    uint8_t offset = APDU_OFFSET_CDATA;

    do {
        pin->attempts = apdu->buffer[offset++];
        if (pin->attempts == 0x00) {
            break;
        }
        pin->len = apdu->buffer[offset++];
        if (pin->len > PIN_BUFFER_LENGTH) {
            break;
        }

        memcpy(pin->buffer, &apdu->buffer[offset], pin->len);
        pin->state = PIN_STATE_NOT_VERIFIED;
        sw = SW_OK;
    } while (0);

    return sw;
}

ISO_SW
pin_verify(PIN* pin, Apdu* apdu)
{
    ISO_SW sw = SW_OK;
    uint8_t pin_len = apdu->header.len;
    uint8_t flag = PIN_STATE_VERIFIED;

    do {
        if (pin_len != pin->len) {
            flag = PIN_STATE_NOT_VERIFIED;
            break;
        }
        if (memcmp(pin->buffer, &apdu->buffer[APDU_OFFSET_CDATA], pin_len) != 0x00) {
            flag = PIN_STATE_NOT_VERIFIED;
            break;
        }
    } while (0);

    if (flag == PIN_STATE_VERIFIED) {
        pin->state = PIN_STATE_VERIFIED;
        return sw;
    }
    
    pin->attempts -= 1;
    sw = (pin->attempts <= 0) ? SW_PIN_BLOCKED : (SW_WRONG_PIN | pin->attempts);
    
    return sw;
}

ISO_SW
pin_reset(PIN* pin)
{
    pin->state = PIN_STATE_NOT_VERIFIED;
    return SW_OK;
}

ISO_SW
pin_unblock(PIN* pin)
{
    ISO_SW sw = SW_OK;

    return sw;
}