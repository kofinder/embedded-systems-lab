
#include "stm32f4xx_hal.h"

// ============================================================
// STM32 Project 03: Button External Interrupt (EXTI)
//
// Board: STM32F429I-DISCOVERY
// MCU:   STM32F429ZIT6
//
// USER B1   -> PA0  (Active HIGH)
// Green LD3 -> PG13 (Active HIGH)
// Red LD4   -> PG14 (Active HIGH)
//
// One accepted button press toggles LD3.
// Debounce interval: 30 milliseconds.
// ============================================================

// Pin definitions
constexpr uint16_t BUTTON_PIN = GPIO_PIN_0;
constexpr uint16_t GREEN_LED  = GPIO_PIN_13;
constexpr uint16_t RED_LED    = GPIO_PIN_14;

constexpr uint32_t DEBOUNCE_MS = 30U;

// Shared between interrupt and main code.
// The ISR writes these values.
volatile bool edgePending = false;
volatile uint32_t lastEdgeTick = 0;
volatile uint32_t interruptCount = 0;

// Diagnostic variables for GDB.
volatile uint32_t acceptedPressCount = 0;
volatile uint32_t buttonState = 0;
volatile uint32_t ledState = 0;
volatile uint32_t startupStage = 0;

// Tracks whether the current press was accepted.
// Only main() accesses this.
static bool pressLatched = false;

// ============================================================
// SysTick interrupt
// ============================================================
extern "C" void SysTick_Handler(void)
{
    HAL_IncTick();
}

// ============================================================
// EXTI0 interrupt service routine
// ============================================================
extern "C" void EXTI0_IRQHandler(void)
{
    HAL_GPIO_EXTI_IRQHandler(BUTTON_PIN);
}

// ============================================================
// HAL GPIO EXTI callback
//
// Called by HAL_GPIO_EXTI_IRQHandler().
// Keep this function short.
// ============================================================
extern "C" void HAL_GPIO_EXTI_Callback(
    uint16_t GPIO_Pin
)
{
    if (GPIO_Pin == BUTTON_PIN)
    {
        // Save the time of the latest edge.
        lastEdgeTick = HAL_GetTick();

        // Signal the main application.
        edgePending = true;

        // Count raw interrupts for debugging.
        interruptCount++;
    }
}

// ============================================================
// GPIO initialization
// ============================================================
static void setupGPIO()
{
    // Enable GPIO peripheral clocks.
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOG_CLK_ENABLE();

    // --------------------------------------------------------
    // Configure LD3 and LD4 as digital outputs.
    // --------------------------------------------------------
    GPIO_InitTypeDef leds = {};

    leds.Pin = GREEN_LED | RED_LED;
    leds.Mode = GPIO_MODE_OUTPUT_PP;
    leds.Pull = GPIO_NOPULL;
    leds.Speed = GPIO_SPEED_FREQ_LOW;

    HAL_GPIO_Init(GPIOG, &leds);

    // Both LEDs initially OFF.
    HAL_GPIO_WritePin(
        GPIOG,
        GREEN_LED | RED_LED,
        GPIO_PIN_RESET
    );

    // --------------------------------------------------------
    // Configure PA0 as an external interrupt input.
    // --------------------------------------------------------
    GPIO_InitTypeDef button = {};

    button.Pin = BUTTON_PIN;

    // Detect both press and release.
    button.Mode = GPIO_MODE_IT_RISING_FALLING;

    // The Discovery board provides button biasing.
    button.Pull = GPIO_NOPULL;

    HAL_GPIO_Init(GPIOA, &button);

    // Clear any stale EXTI0 pending request.
    __HAL_GPIO_EXTI_CLEAR_IT(BUTTON_PIN);

    // --------------------------------------------------------
    // Configure NVIC for EXTI0.
    // --------------------------------------------------------
    HAL_NVIC_SetPriority(EXTI0_IRQn, 5, 0);
    HAL_NVIC_EnableIRQ(EXTI0_IRQn);
}

// ============================================================
// Startup hardware test
// ============================================================
static void testLEDs()
{
    // Green LED ON
    HAL_GPIO_WritePin(
        GPIOG, GREEN_LED, GPIO_PIN_SET
    );

    HAL_Delay(300);

    // Green OFF, Red ON
    HAL_GPIO_WritePin(
        GPIOG, GREEN_LED, GPIO_PIN_RESET
    );

    HAL_GPIO_WritePin(
        GPIOG, RED_LED, GPIO_PIN_SET
    );

    HAL_Delay(300);

    // Both OFF
    HAL_GPIO_WritePin(
        GPIOG,
        GREEN_LED | RED_LED,
        GPIO_PIN_RESET
    );
}

// ============================================================
// Process one stable button state
// ============================================================
static void processButton()
{
    GPIO_PinState state =
        HAL_GPIO_ReadPin(GPIOA, BUTTON_PIN);

    if (state == GPIO_PIN_SET)
    {
        buttonState = 1U;

        // Accept only one press until release.
        if (!pressLatched)
        {
            pressLatched = true;

            HAL_GPIO_TogglePin(
                GPIOG, GREEN_LED
            );

            acceptedPressCount++;

            ledState =
                (GPIOG->ODR & GREEN_LED) ? 1U : 0U;
        }
    }
    else
    {
        buttonState = 0U;

        // Re-arm for the next press.
        pressLatched = false;
    }
}

// ============================================================
// Main application
// ============================================================
int main()
{
    startupStage = 1U;

    HAL_Init();

    startupStage = 2U;

    setupGPIO();

    startupStage = 3U;

    testLEDs();

    // Establish a clean starting state.
    // Press the button only after startup test.
    pressLatched =
        (HAL_GPIO_ReadPin(GPIOA, BUTTON_PIN)
         == GPIO_PIN_SET);

    buttonState = pressLatched ? 1U : 0U;

    __disable_irq();
    edgePending = false;
    __enable_irq();

    startupStage = 4U;

    while (1)
    {
        bool ready = false;

        // Snapshot the latest interrupt state.
        __disable_irq();

        bool pending = edgePending;
        uint32_t tick = lastEdgeTick;

        __enable_irq();

        // Check whether 30 ms elapsed after
        // the latest electrical transition.
        if (pending &&
            (uint32_t)(HAL_GetTick() - tick)
                >= DEBOUNCE_MS)
        {
            // Confirm no newer interrupt arrived
            // before consuming the event.
            __disable_irq();

            if (edgePending && lastEdgeTick == tick)
            {
                edgePending = false;
                ready = true;
            }

            __enable_irq();

            if (ready)
            {
                processButton();
            }
        }

        // Sleep until an interrupt wakes the CPU.
        // SysTick normally wakes it every 1 ms.
        __WFI();
    }
}


