#include "drv8833.h"

void init_drv8833(){
    // Make the pin connected to IN1 PWM at 20kHz.
    gpio_set_function(motor_IN1, GPIO_FUNC_PWM);
    unsigned int slice_m1a = pwm_gpio_to_slice_num(motor_IN1);
    pwm_set_clkdiv(slice_m1a, 3);
    pwm_set_wrap(slice_m1a, 2500);
    pwm_set_gpio_level(motor_IN1, 2500);
    pwm_set_enabled(slice_m1a, true);
    // Make the pin connected to IN2 a digital output to control the direction. 
    gpio_set_function(motor_IN2, GPIO_FUNC_PWM);
    unsigned int slice_m1b = pwm_gpio_to_slice_num(motor_IN2);
    pwm_set_clkdiv(slice_m1b, 3);
    pwm_set_wrap(slice_m1b, 2500);
    pwm_set_gpio_level(motor_IN2, 2500); // brake: 100%
    pwm_set_enabled(slice_m1b, true);

    gpio_set_function(motor_IN3, GPIO_FUNC_PWM);
    unsigned int slice_m2a = pwm_gpio_to_slice_num(motor_IN3);
    pwm_set_clkdiv(slice_m2a, 3);
    pwm_set_wrap(slice_m2a, 2500);
    pwm_set_gpio_level(motor_IN3, 2500);
    pwm_set_enabled(slice_m2a, true);

    gpio_set_function(motor_IN4, GPIO_FUNC_PWM);
    unsigned int slice_m2b = pwm_gpio_to_slice_num(motor_IN4);
    pwm_set_clkdiv(slice_m2b, 3);
    pwm_set_wrap(slice_m2b, 2500);
    pwm_set_gpio_level(motor_IN4, 2500);
    pwm_set_enabled(slice_m2b, true);

    gpio_init(hbridge_sleep);
    gpio_set_dir(hbridge_sleep, GPIO_OUT);
    gpio_put(hbridge_sleep, 1);  
}

void set_motor1(float dutycycle) {
    if (dutycycle >= 0 && dutycycle <= 100) {
        pwm_set_gpio_level(motor_IN1, 2500);
        pwm_set_gpio_level(motor_IN2, ((100.0 - dutycycle) / 100.0) * 2500);
    } else if (dutycycle >= -100 && dutycycle < 0) {
        pwm_set_gpio_level(motor_IN1, ((100.0 - fabs(dutycycle)) / 100.0) * 2500);
        pwm_set_gpio_level(motor_IN2, 2500);
    } else {
        pwm_set_gpio_level(motor_IN1, 2500);
        pwm_set_gpio_level(motor_IN2, 2500);
    }
}

void set_motor2(float dutycycle) {
    if (dutycycle >= 0 && dutycycle <= 100) {
        pwm_set_gpio_level(motor_IN3, 2500);
        pwm_set_gpio_level(motor_IN4, ((100.0 - dutycycle) / 100.0) * 2500);
    } else if (dutycycle >= -100 && dutycycle < 0) {
        pwm_set_gpio_level(motor_IN3, ((100.0 - fabs(dutycycle)) / 100.0) * 2500);
        pwm_set_gpio_level(motor_IN4, 2500);
    } else {
        pwm_set_gpio_level(motor_IN3, 2500);
        pwm_set_gpio_level(motor_IN4, 2500);
    }
}

void stop_all() {
    set_motor1(0);
    set_motor2(0);
}
