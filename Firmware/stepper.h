#ifndef STEPPER_H
#define STEPPER_H

#include "pico/stdlib.h"
#include "hardware/gpio.h"

#define STEPPER_DIR_PIN 16
#define STEPPER_STEP_PIN 17

void init_stepper();
void set_stepper_direction(bool clockwise);
void step_once();

extern volatile bool stepper_moving;

#endif