# MILO 3DoF End Effector — Wrist Module

A three degree-of-freedom wrist end effector for the MedMakers MILO assistive robotic arm.
Adds pitch, roll, and yaw orientation control at the tool tip via a bevel gear differential
and timing belt drive, controlled autonomously by a Google Cloud Vision eye-tracking pipeline.

---

## Firmware (Raspberry Pi Pico 2 — C)

**milo-wrist-399.c**
Main firmware entry point. Initializes all hardware peripherals, starts the repeating stepper
timer, and runs the serial command parser loop. Receives single-character commands over USB
and dispatches them to the appropriate motor control functions.

**drv8833.c / drv8833.h**
Driver for the DRV8833 dual H-bridge controlling both DC gearmotors for pitch and roll.
Implements PWM output at 20kHz on four GPIO pins with duty cycle control from -100 to +100.
Exposes set_motor1() and set_motor2() functions used by the main command parser.

**stepper.c / stepper.h**
Driver for the Nema 17 bipolar stepper motor via the DRV8825 driver.
Uses a repeating hardware timer interrupt firing at 200Hz to generate step pulses on GP19
with direction controlled by GP20. Supports single-step mode for homing step counting.

**limits.c / limits.h**
Reads and debounces all four HiLetgo KW12-3 limit switches on GP2, GP3, GP4, and GP5.
Switches are wired normally open to GPIO pull-up inputs so a broken wire triggers a safe stop.
Exposes a read_limits() function that returns the state of all four switches as a struct.

**CMakeLists.txt**
Build configuration for the Pico SDK. Declares the executable, links pico_stdlib,
hardware_pwm, and hardware_gpio, and enables USB serial output for the command interface.

---

## Python Control Stack (Laptop)

**milo_vision.py**
Main integrated pipeline that runs the full system. Calls home_system() on startup,
then enters the vision loop — capturing camera frames, calling Google Cloud Vision face
detection, computing eye midpoint offsets, and dispatching motor commands over serial.
Activates a sweep search pattern automatically after three seconds with no face detected.

**motion.py**
Pure decision logic module. Takes x_offset and y_offset values between -1.0 and +1.0
from the vision pipeline and returns a single character motor command. Prioritizes the
larger axis error and applies a 0.1 deadband so the arm holds still when the eyes are
approximately centered.

**homing.py**
Automated homing sequence that runs before the vision loop begins. Drives the yaw axis
to both limit switches while counting stepper steps to find the full range, then returns
to the calculated center position. Drives pitch up to its limit switch then times a
fixed descent to reach the home position.

**client.py**
Manual serial testing tool for bench debugging. Opens the serial port to the Pico and
runs an input loop that sends whatever character the user types directly to the firmware.
Used to test individual motor commands and verify limit switch responses during development.

**vision_test.py**
Standalone eye tracking test that runs the Google Cloud Vision pipeline on the laptop
camera without any serial connection or motor commands. Displays the camera feed with
eye positions, midpoint, bounding box, and offset values overlaid for visual validation
of the detection pipeline before hardware integration.

---

## Hardware

- Raspberry Pi Pico 2
- 2x Pololu 986:1 Micro Metal Gearmotors + DRV8833 dual H-bridge
- Nema 17 Bipolar Stepper Motor + DRV8825 driver
- 4x HiLetgo KW12-3 SPDT roller lever limit switches
- GT2-2M timing belt and pinion gear for yaw axis
- Bevel gear differential for pitch and roll

---

## Wiring — GPIO Pin Assignments

| Signal | GPIO Pin |
|---|---|
| Motor IN1 | GP15 |
| Motor IN2 | GP14 |
| Motor IN3 | GP13 |
| Motor IN4 | GP12 |
| H-bridge sleep | GP18 |
| Stepper STEP | GP19 |
| Stepper DIR | GP20 |
| Limit yaw CW | GP2 |
| Limit yaw CCW | GP3 |
| Limit pitch up | GP4 |
| Limit pitch down | GP5 |

---

## CAD

All CAD files are designed in Onshape.
[Open Onshape Document](https://cad.onshape.com/documents/3520a84bda43a32b0824e5a4/w/ddb6a0ca105712c0b3e8dbb9/e/792a2527fc467929a78f795c?renderMode=0&uiState=69cf1c06a611dd032129dc56)

STEP exports of individual parts are available in the cad/exports/ folder.

---

## Project Status

Final mechanical assembly and integration testing pending arrival of ordered parts
(GT2 belts, pinion gears, shims, bearings, camera). Target completion end of Week 2
Spring Quarter 2026.

---

*Northwestern University — ME399 Independent Study*
*Dev Jhaveri — MedMakers MILO Team*