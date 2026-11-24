
#include "stm32f4xx_hal.h"

constexpr uint16_t LED_PIN = GPIO_PIN_13 | GPIO_PIN_14;
constexpr uint32_t LED_DELAY_MS = 1000;
constexpr uint16_t LED_GREEN_PIN = GPIO_PIN_13;
constexpr uint16_t LED_RED_PIN = GPIO_PIN_14;

void setupGPIO() {

    // Enable GPIOG peripheral clock.
    __HAL_RCC_GPIOG_CLK_ENABLE();

    //
    GPIO_InitTypeDef gpio = {};
    gpio.Pin = LED_PIN;
    gpio.Mode = GPIO_MODE_OUTPUT_PP;
    gpio.Pull = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;

    //
    HAL_GPIO_Init(GPIOG, &gpio);
}

extern "C" void SysTick_Handler() {
    HAL_IncTick();
}

int main() {
    HAL_Init();
    setupGPIO();

    uint32_t counter = 0;

    while(true) {
        HAL_GPIO_WritePin(GPIOG, LED_GREEN_PIN, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOG, LED_RED_PIN, GPIO_PIN_RESET);

        counter++;
        HAL_Delay(LED_DELAY_MS);

        HAL_GPIO_WritePin(GPIOG, LED_GREEN_PIN, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(GPIOG, LED_RED_PIN, GPIO_PIN_SET);

        counter++;
        HAL_Delay(LED_DELAY_MS);
    }

}
