#include "main.h"
#include "apdu.h"

extern UART_HandleTypeDef huart1;

static uint8_t apdu_buff[APDU_BUFFER_SIZE];
static APDU* apdu_ref;

static HAL_StatusTypeDef
apdu_transmit(void)
{
    HAL_StatusTypeDef res = HAL_UART_Transmit(&huart1, apdu_buff, APDU_BUFFER_SIZE, HAL_MAX_DELAY);
    return res;
}

static HAL_StatusTypeDef
apdu_receive(void)
{
    HAL_StatusTypeDef res = HAL_UART_Receive(&huart1, apdu_buff, APDU_BUFFER_SIZE, HAL_MAX_DELAY);
    apdu_ref->in_data_len = apdu_buff[APDU_OFFSET_Lc];
    return res;
}

void
apdu_init(APDU* apdu) {
    apdu->in_data_len = 0;
    apdu->buff        = apdu_buff;
    apdu->transmit    = apdu_transmit;
    apdu->receive     = apdu_receive;
    
    apdu_ref = apdu; /* initialize module local variable. */
}