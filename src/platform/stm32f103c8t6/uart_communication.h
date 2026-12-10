#ifndef FUNFS_STM32_UART_H
#define FUNFS_STM32_UART_H

#include "main.h"
#include "iso7816.h"

extern UART_HandleTypeDef huart1;

uint16_t uart_init(void);
uint8_t  uart_receive(uint8_t *cdata);
void     uart_send(uint8_t *rdata, uint16_t len, ISO_SW sw);

#endif /* FUNFS_STM32_UART_H */