#include "stepper.h"

volatile bool stepper_moving = false;

void init_stepper() {
    gpio_init(STEPPER_DIR_PIN);
    gpio_set_dir(STEPPER_DIR_PIN, GPIO_OUT);
    gpio_put(STEPPER_DIR_PIN, 0);

    gpio_init(STEPPER_STEP_PIN);
    gpio_set_dir(STEPPER_STEP_PIN, GPIO_OUT);
    gpio_put(STEPPER_STEP_PIN, 0);
}

void set_stepper_direction(bool clockwise) {
    gpio_put(STEPPER_DIR_PIN, clockwise ? 1 : 0);
}

void step_once() {
    gpio_put(STEPPER_STEP_PIN, 1);
    sleep_us(10);
    gpio_put(STEPPER_STEP_PIN, 0);
}