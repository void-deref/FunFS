#include "uart_communication.h"

UART_HandleTypeDef huart1;
static void MX_GPIO_Init(void);
static void MX_USART1_UART_Init(void);

uint16_t
uart_init(void)
{
    MX_GPIO_Init();
    MX_USART1_UART_Init();
    return 0;
}

/**
 * The first call to HAL_UART_Receive() expects 5 bytes of header
 * then, if Lc isn't 0x00, waits for the Lc bytes of CDATA
 */
uint8_t
uart_receive(uint8_t *cdata)
{
    uint8_t len = 0;
    HAL_UART_Receive(&huart1, cdata, 5, HAL_MAX_DELAY);
    len = cdata[4];
    if (len != 0x00) {
        HAL_UART_Receive(&huart1, &cdata[5], len, HAL_MAX_DELAY);
    }
    return len;
}

/**
 * The first call to HAL_UART_Transmit() sends the number of bytes
 * the Host must expect.
 * The second call sends the RDATA bytes.
 */
void
uart_send(uint8_t *rdata, uint16_t len, ISO_SW sw)
{
    rdata[len] = sw >> 8;
    rdata[len + 1] = sw & 0xFF;
    len += 2;

    HAL_UART_Transmit(&huart1, (uint8_t*)&len, 2, HAL_MAX_DELAY);
    HAL_UART_Transmit(&huart1, rdata, len, HAL_MAX_DELAY);
}

/**
  * @brief USART1 Initialization Function
  * @param None
  * @retval None
  */
static void
MX_USART1_UART_Init(void)
{
    huart1.Instance = USART1;
    huart1.Init.BaudRate = 115200;
    huart1.Init.WordLength = UART_WORDLENGTH_8B;
    huart1.Init.StopBits = UART_STOPBITS_1;
    huart1.Init.Parity = UART_PARITY_NONE;
    huart1.Init.Mode = UART_MODE_TX_RX;
    huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
    huart1.Init.OverSampling = UART_OVERSAMPLING_16;
    if (HAL_UART_Init(&huart1) != HAL_OK)
    {
        Error_Handler();
    }
}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void
MX_GPIO_Init(void)
{
    /* GPIO Ports Clock Enable */
    __HAL_RCC_GPIOD_CLK_ENABLE();
    __HAL_RCC_GPIOA_CLK_ENABLE();
}