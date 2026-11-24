
#include "stm32f4xx_hal.h"

// ============================================================
// STM32F429I-DISCOVERY — GPIO Button and LED Project
//
// USER button B1 -> PA0 (active HIGH)
// Green LED LD3 -> PG13 (active HIGH)
// Red LED   LD4 -> PG14 (active HIGH)
//
// Press B1:   Green LED ON
// Release B1: Green LED OFF
// ============================================================

constexpr uint16_t BUTTON_PIN = GPIO_PIN_0;
constexpr uint16_t GREEN_LED  = GPIO_PIN_13;
constexpr uint16_t RED_LED    = GPIO_PIN_14;

// Values available to inspect in GDB.
// These are diagnostic snapshots, not hardware registers.
volatile uint32_t buttonState = 0;
volatile uint32_t loopCounter = 0;

// ------------------------------------------------------------
// GPIO Initialization
// ------------------------------------------------------------
static void setupGPIO()
{
    // 1. Enable peripheral clocks.
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOG_CLK_ENABLE();

    // 2. Configure PA0 (USER button) as digital input.
    GPIO_InitTypeDef button = {};

    button.Pin  = BUTTON_PIN;
    button.Mode = GPIO_MODE_INPUT;
    button.Pull = GPIO_NOPULL;

    HAL_GPIO_Init(GPIOA, &button);

    // 3. Configure PG13 and PG14 as digital outputs.
    GPIO_InitTypeDef leds = {};

    leds.Pin   = GREEN_LED | RED_LED;
    leds.Mode  = GPIO_MODE_OUTPUT_PP;
    leds.Pull  = GPIO_NOPULL;
    leds.Speed = GPIO_SPEED_FREQ_LOW;

    HAL_GPIO_Init(GPIOG, &leds);

    // 4. Initially turn both LEDs OFF.
    HAL_GPIO_WritePin(
        GPIOG,
        GREEN_LED | RED_LED,
        GPIO_PIN_RESET
    );
}

// ------------------------------------------------------------
// Application Entry Point
// ------------------------------------------------------------
int main()
{
    // Initialize the STM32 HAL.
    HAL_Init();

    // Configure GPIO peripherals.
    setupGPIO();

    // Main application loop.
    while (1)
    {
        // Read the USER button on PA0.
        GPIO_PinState state =
            HAL_GPIO_ReadPin(GPIOA, BUTTON_PIN);

        // Store the button state for debugging.
        buttonState =
            (state == GPIO_PIN_SET) ? 1U : 0U;

        // Control green LED based on button input.
        HAL_GPIO_WritePin(GPIOG, GREEN_LED, state);

        // Keep red LED off.
        HAL_GPIO_WritePin(
            GPIOG, RED_LED, GPIO_PIN_RESET
        );

        // Increment diagnostic loop counter.
        loopCounter++;
    }
}
