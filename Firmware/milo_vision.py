import serial
import time

ser = serial.Serial('/dev/ttyACM0', 115200)
time.sleep(2)  # wait for Pico to boot

PITCH_HOME_TIME = 1.5  # tune this during testing

def send(cmd):
    ser.write((cmd + '\n').encode())
    time.sleep(0.02)

def get_limits():
    send('l')
    response = ser.readline().decode().strip()
    if len(response) == 4:
        return {
            'yaw_cw':      response[0] == '1',
            'yaw_ccw':     response[1] == '1',
            'pitch_up':    response[2] == '1',
            'pitch_down':  response[3] == '1'
        }
    return None

def yaw_cw_hit():
    limits = get_limits()
    return limits['yaw_cw'] if limits else False

def yaw_ccw_hit():
    limits = get_limits()
    return limits['yaw_ccw'] if limits else False

def pitch_down_hit():
    limits = get_limits()
    return limits['pitch_down'] if limits else False

def home_system():
    print("--- Starting Homing Sequence ---")

    # step 1 — drive yaw clockwise until limit hit
    print("Homing yaw: driving clockwise...")
    send('a')
    while not yaw_cw_hit():
        time.sleep(0.05)
    send('x')
    time.sleep(0.3)
    print("Yaw CW limit hit")

    # step 2 — drive yaw anticlockwise, time the full range
    print("Driving to yaw CCW limit...")
    start = time.time()
    send('d')
    while not yaw_ccw_hit():
        time.sleep(0.05)
    total_yaw_time = time.time() - start
    send('x')
    time.sleep(0.3)
    print(f"Yaw CCW limit hit, total range time: {total_yaw_time:.2f}s")

    # step 3 — drive back to yaw center
    print("Centering yaw...")
    send('a')
    time.sleep(total_yaw_time / 2)
    send('x')
    time.sleep(0.3)
    print("Yaw centered")

    # step 4 — drive pitch down until limit hit
    print("Homing pitch: driving down...")
    send('s')
    while not pitch_down_hit():
        time.sleep(0.05)
    send('x')
    time.sleep(0.3)
    print("Pitch down limit hit")

    # step 5 — drive pitch up to camera home position
    print(f"Moving to pitch home position ({PITCH_HOME_TIME}s)...")
    send('w')
    time.sleep(PITCH_HOME_TIME)
    send('x')
    time.sleep(0.3)

    print("--- Homing Complete, System Ready ---")

# run homing on startup before vision loop begins
home_system()

# your vision loop goes here
print("Starting vision loop...")
while True:
    # vision code here
    pass