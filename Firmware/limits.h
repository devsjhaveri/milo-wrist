#ifndef LIMITS_H
#define LIMITS_H

#include "pico/stdlib.h"

#define LIMIT_YAW_CW    1   
#define LIMIT_YAW_CCW   2   
#define LIMIT_PITCH_UP  4
/* #define LIMIT_PITCH_DOWN 6 
 */
void init_limit_switches();
bool limit_triggered(uint pin);

#endif