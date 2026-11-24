#include "stm32f4xx_hal.h"
#include <cstdint>

static UART_HandleTypeDef uart{};
static void led(bool on){HAL_GPIO_WritePin(GPIOG,GPIO_PIN_13,on?GPIO_PIN_SET:GPIO_PIN_RESET);}
static void fail(){led(false);while(true){HAL_Delay(100);}}
static void setup_gpio(){
    __HAL_RCC_GPIOG_CLK_ENABLE();GPIO_InitTypeDef gpio{};
    HAL_GPIO_WritePin(GPIOG,GPIO_PIN_13|GPIO_PIN_14,GPIO_PIN_RESET);
    gpio.Pin=GPIO_PIN_13|GPIO_PIN_14;gpio.Mode=GPIO_MODE_OUTPUT_PP;gpio.Pull=GPIO_NOPULL;gpio.Speed=GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOG,&gpio);
    __HAL_RCC_GPIOA_CLK_ENABLE();__HAL_RCC_USART1_CLK_ENABLE();
    gpio.Pin=GPIO_PIN_9|GPIO_PIN_10;gpio.Mode=GPIO_MODE_AF_PP;gpio.Pull=GPIO_PULLUP;gpio.Speed=GPIO_SPEED_FREQ_LOW;
    gpio.Alternate=GPIO_AF7_USART1;HAL_GPIO_Init(GPIOA,&gpio);
}
// Explicit C linkage: overrides weak HAL startup definitions when using C++.
extern "C" void SysTick_Handler(void){HAL_IncTick();}
int main(){
    HAL_Init();
    // Reset default HSI system clock (16 MHz) is sufficient for UART and LEDs.
    setup_gpio();led(false);
    uart.Instance=USART1;uart.Init.BaudRate=115200;uart.Init.WordLength=UART_WORDLENGTH_8B;
    uart.Init.StopBits=UART_STOPBITS_1;uart.Init.Parity=UART_PARITY_NONE;uart.Init.Mode=UART_MODE_TX_RX;
    uart.Init.HwFlowCtl=UART_HWCONTROL_NONE;uart.Init.OverSampling=UART_OVERSAMPLING_16;
    if(HAL_UART_Init(&uart)!=HAL_OK)fail();
    uint32_t last=HAL_GetTick();
    for(;;){
        uint8_t byte=0;auto status=HAL_UART_Receive(&uart,&byte,1,20);
        if(status==HAL_OK){
            if(byte=='0'||byte=='1'){led(byte=='1');last=HAL_GetTick();}
            else{led(false);} // malformed byte forces off
        }else if(status!=HAL_TIMEOUT){led(false);__HAL_UART_CLEAR_OREFLAG(&uart);}
        if(static_cast<uint32_t>(HAL_GetTick()-last)>=500U)led(false);
    }
}
