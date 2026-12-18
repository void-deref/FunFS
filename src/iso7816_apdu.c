#include "iso7816_apdu.h"
#include "iso7816_cmd.h"

#if defined(FUNFS_DBG_MODE)
    #include "simulator/udp_communication.h"
#else
    #include "stm32f103c8t6/uart_communication.h"
#endif /* FUNFS_DBG_MODE */

ISO_SW
apdu_process(Apdu *apdu)
{
    ISO_SW sw = SW_CLA_NOT_SUPPORTED;

    do {
        if (apdu->header.cla == 0x00) {
            switch (apdu->header.ins) {
                case APDU_INS_CREATE_FILE: {
                    sw = iso_create_file(apdu);
                } break;
                case APDU_INS_SELECT: {
                    sw = iso_select(apdu);
                } break;
                case APDU_INS_ACTIVATE:
                case APDU_INS_DEACTIVATE:
                case APDU_INS_TERMINATE: {
                    sw = lcs_handing(apdu);
                } break;
                case APDU_INS_READ_BINARY: {
                    sw = iso_read_binary(apdu);
                } break;
                case APDU_INS_WRITE_BINARY: {
                    sw = iso_write_binary(apdu);
                } break;
                case APDU_INS_CHANGE_REFERENCE_DATA: {
                    sw = iso_change_reference_data(apdu);
                } break;
                case APDU_INS_VERIFY: {
                    sw = iso_verify(apdu);
                } break;
                default: {
                    sw = SW_INS_NOT_SUPPORTED;
                } break;
            }
        } else if (apdu->header.cla == 0x80) {
            switch (apdu->header.ins) {
                case APDU_INS_PROP_RESET_CARD: {
                    sw = prop_reset_card();
                } break;
                case APDU_INS_PROP_AVAIABLE_MEMORY: {
                    sw = prop_get_available_memory(apdu);
                } break;
                default: {
                    sw = SW_INS_NOT_SUPPORTED;
                } break;
            }
        }

    } while (0);

    return sw;
}

int16_t
apdu_receive_cdata(Apdu *apdu)
{
    int len = 0;
    memset(apdu->buffer, 0x00, APDU_BUFFER_LEN);
#if defined(FUNFS_DBG_MODE)
    len = udp_receive(apdu->buffer);
#else
    len = uart_receive(apdu->buffer);
#endif /* FUNFS_DBG_MODE */
    apdu->resp_len = 0;
    return len;
}

void
apdu_send_rdata(uint8_t *rdata, uint16_t len, ISO_SW sw)
{
#if defined(FUNFS_DBG_MODE)
    udp_send(rdata, len, sw);
#else
    uart_send(rdata, len, sw);
#endif /* FUNFS_DBG_MODE */
}