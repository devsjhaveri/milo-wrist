#include "limits.h"

void init_limit_switches() {
    uint limit_pins[] = {
        LIMIT_YAW_CW,
        LIMIT_YAW_CCW,
        LIMIT_PITCH_UP,
/*         LIMIT_PITCH_DOWN
 */    };

    for (int i = 0; i < 3 /* 4 for with limit pitch down  */; i++) {
        gpio_init(limit_pins[i]);
        gpio_set_dir(limit_pins[i], GPIO_IN);
        gpio_pull_up(limit_pins[i]);
    }
}

bool limit_triggered(uint pin) {
    return gpio_get(pin) == 0;
}