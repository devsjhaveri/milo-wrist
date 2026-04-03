#include <stdio.h>
#include "pico/stdlib.h"
#include "drv8833.h"
#include "stepper.h"
#include "limits.h"

#define BUF_SIZE 10

// repeating timer interrupt for stepper
// copied directly from current_control interrupt pattern in assignmentforclass19.c
struct repeating_timer stepper_timer;
struct repeating_timer pitch_limit_timer;

bool stepper_control(struct repeating_timer *t);
bool pitch_limit_control(struct repeating_timer *t);

bool stepper_control(struct repeating_timer *t) {
    if (stepper_moving) {
        bool going_cw = gpio_get(STEPPER_DIR_PIN);
        if (going_cw && limit_triggered(LIMIT_YAW_CW)) {
            stepper_moving = false;
            printf("Stepper stopped: yaw CW limit\r\n");
            return true;
        }
        if (!going_cw && limit_triggered(LIMIT_YAW_CCW)) {
            stepper_moving = false;
            printf("Stepper stopped: yaw CCW limit\r\n");
            return true;
        }
        step_once();
    }
    return true;
}

bool pitch_limit_control(struct repeating_timer *t) {
    if (limit_triggered(LIMIT_PITCH_UP) /* || limit_triggered(LIMIT_PITCH_DOWN) */) {
        stop_all();
        printf("Pitch limit hit: motors stopped\r\n");
    }
    return true;
}

int main() {
    stdio_init_all();
    init_drv8833();
    init_stepper();
    init_limit_switches();

    add_repeating_timer_ms(-5, stepper_control, NULL, &stepper_timer);
    add_repeating_timer_ms(-5, pitch_limit_control, NULL, &pitch_limit_timer);


    char buffer[BUF_SIZE];

    while (true) {
        scanf("%s", buffer);
        switch (buffer[0]) {
            case 'w': {
                if (limit_triggered(LIMIT_PITCH_UP)) {
                    printf("Limit hit: pitch up blocked\r\n");
                    break;
                }
                set_motor1(60);
                set_motor2(60);
                printf("Pitch up\r\n");
                break;
            }

            case 's': {
/*                 if (limit_triggered(LIMIT_PITCH_DOWN)) {
                    printf("Limit hit: pitch down blocked\r\n");
                    break;
                } */
                set_motor1(-60);
                set_motor2(-60);
                printf("Pitch down\r\n");
                break;
            }

            case 'q': {
                set_motor1(60);
                set_motor2(-60);
                printf("Roll left\r\n");
                break;
            }

            case 'e': {
                set_motor1(-60);
                set_motor2(60);
                printf("Roll right\r\n");
                break;
            }

            case 'a': {
                if (limit_triggered(LIMIT_YAW_CW)) {
                    printf("Limit hit: yaw CW blocked\r\n");
                    break;
                }
                set_stepper_direction(true);
                stepper_moving = true;
                printf("Yaw clockwise\r\n");
                break;
            }

            case 'd': {
                 if (limit_triggered(LIMIT_YAW_CCW)){
                    printf("Limit hit: yaw CCW blocked\r\n");
                    break;
                }     
                set_stepper_direction(false);
                stepper_moving = true;
                printf("Yaw anticlockwise\r\n");
                break;
            }

            case 'x': {
                stop_all();
                stepper_moving = false;
                printf("All stopped\r\n");
                break;
            }

            case 'f': {
                float duty = 0;
                scanf("%f", &duty);
                set_motor1(duty);
                printf("Motor1 duty: %f\r\n", duty);
                break;
            }

            case 'g': {
                float duty = 0;
                scanf("%f", &duty);
                set_motor2(duty);
                printf("Motor2 duty: %f\r\n", duty);
                break;
            }
            case 'l': {
                printf("%d%d%d%d\r\n",
                limit_triggered(LIMIT_YAW_CW),
                limit_triggered(LIMIT_YAW_CCW),
                limit_triggered(LIMIT_PITCH_UP),
                0
                /* ,
                limit_triggered(LIMIT_PITCH_DOWN) */);
            break;
}
            case 'v': {
            gpio_init(19);
                gpio_set_dir(19, GPIO_OUT);
                for (int i = 0; i < 10; i++) {
                    gpio_put(19, 1);
                    sleep_ms(500);
                    gpio_put(19, 0);
                    sleep_ms(500);
                }
                printf("Done toggling GP19\r\n");
            break;
        }
            case 'z': {
                int steps = 0;
                scanf("%d", &steps);
                for (int i = 0; i < steps; i++) {
                    step_once();
                    sleep_us(5000);
                }
                printf("Stepped %d\r\n", steps);
            break;
        }
        default: {
        printf("Unknown command\r\n");
        break;
        } 
        }
    }
}