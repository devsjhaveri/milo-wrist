#ifndef DRV8833_H
#define DRV8833_H

#include <stdio.h>
#include "pico/stdlib.h"
#include "hardware/pwm.h"
#include <math.h>

#define motor_IN1 15
#define motor_IN2 14
#define motor_IN3 13
#define motor_IN4 12
#define hbridge_sleep 18

void init_drv8833();
void set_motor1(float dutycycle);
void set_motor2(float dutycycle);
void stop_all();

#endif