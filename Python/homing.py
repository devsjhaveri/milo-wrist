import serial
import time

ser = serial.Serial('/dev/tty.usbmodem101', 115200)
time.sleep(2)

PITCH_HOME_TIME = 3.0  # have to tune this during testing

def send(command):
    ser.write((command + '\n').encode())
    response = ser.readline().decode().strip()
    return response

def get_limits():
    response = send('l')  # returns something like "0001"
    return {
        'yaw_cw':    response[0] == '1',
        'yaw_ccw':   response[1] == '1',
        'pitch_up':  response[2] == '1',
        'pitch_down': response[3] == '1'

        #Ch0 is yaw CW, Ch1 is yaw CCW, Ch2 is pitch up, Ch3 is pitch down.
    }

def home_yaw():
    print("Homing yaw...")
    print("Driving to CW limit...")
    send('a') 
    
    # poll limit switch while stepping
    # we need to count steps so we do this differently
    # tell pico to step one at a time and count in python

    step_count = 0
    while True:
        send('z 1')  # single step command (add this to pico firmware)
        step_count_to_cw = step_count
        limits = get_limits()
        if limits['yaw_cw']:
            send('x')
            break
        step_count += 1
        time.sleep(0.005)  # 5ms between steps = 200Hz

    print(f"CW limit hit after {step_count} steps")
    time.sleep(0.3)

    # step 2 — drive to CCW limit, count steps
    print("Driving to CCW limit...")
    send('d')  # start yaw CCW
    step_count = 0
    while True:
        send('z 1')
        limits = get_limits()
        if limits['yaw_ccw']:
            send('x')
            break
        step_count += 1
        time.sleep(0.005)

    total_steps = step_count
    print(f"CCW limit hit, total range = {total_steps} steps")
    time.sleep(0.3)

    # step 3 — drive back exactly half the steps to center
    center_steps = total_steps // 2
    print(f"Centering: driving {center_steps} steps CW...")
    send('a')
    for i in range(center_steps):
        send('z 1')
        time.sleep(0.005)
    send('x')
    print("Yaw centered")

def home_pitch():
    print("Homing pitch...")

    send('w')                         
    while not get_limits()['pitch_up']:
        time.sleep(0.05)
    send('x')                       
    time.sleep(0.3)

    send('s')                    # drive pitch down
    time.sleep(PITCH_HOME_TIME)  # wait hardcoded time to reach home
    send('x')                    # stop at home position
    print("Pitch homed")

def home_system():
    print("=== Starting Homing Sequence ===")
    home_yaw()
    home_pitch()
    print("=== Homing Complete ===")

if __name__ == '__main__':
    home_system()