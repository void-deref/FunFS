#include "iso7816_apdu.h"
#include "iso7816_cmd.h"

#if defined(FUNFS_DBG_MODE)
    #include "simulator/simu_udp.h"
#else
    #include "main.h"
    extern UART_HandleTypeDef huart1;
#endif /* FUNFS_DBG_MODE */

ISO_SW
apdu_process(Apdu *apdu)
{
    ISO_SW sw = SW_CLA_NOT_SUPPORTED;

    do
    {
        if (apdu->header.cla == 0x00)
        {
            switch (apdu->header.ins)
            {
            case APDU_INS_CREATE_FILE:
            {
                sw = iso_create_file(apdu);
            }
            break;
            case APDU_INS_SELECT:
            {
                sw = iso_select(apdu);
            }
            break;
            case APDU_INS_ACTIVATE:
            {
                sw = iso_activate(apdu);
            }
            break;
            case APDU_INS_READ_BINARY:
            {
                sw = iso_read_binary(apdu);
            }
            break;
            case APDU_INS_WRITE_BINARY:
            {
                sw = iso_write_binary(apdu);
            }
            break;
            default:
            {
                sw = SW_INS_NOT_SUPPORTED;
            }
            break;
            }
        }
        else if (apdu->header.cla == 0x80)
        {
            switch (apdu->header.ins)
            {
                case APDU_INS_PROP_RESET_CARD:
                {
                    sw = iso_reset_card(apdu);
                }
                break;
                default:
                {
                    sw = SW_INS_NOT_SUPPORTED;
                }
                break;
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
    len = udp_receive_cdata(apdu->buffer);
#else
    HAL_StatusTypeDef res = HAL_UART_Receive(&huart1, apdu->buffer, APDU_BUFFER_LEN, HAL_MAX_DELAY);
    (void)res;
#endif /* FUNFS_DBG_MODE */
    apdu->resp_len = 0;
    return len;
}

void
apdu_send_rdata(uint8_t *rdata, uint16_t len, ISO_SW sw)
{
    rdata[len] = sw >> 8;
    rdata[len + 1] = sw & 0xFF;
    len += 2;
#if defined(FUNFS_DBG_MODE)
    udp_send_cdata(rdata, len);
#else
    HAL_StatusTypeDef res = HAL_UART_Transmit(&huart1, rdata, APDU_BUFFER_LEN, HAL_MAX_DELAY);
    (void)res;
#endif /* FUNFS_DBG_MODE */
}