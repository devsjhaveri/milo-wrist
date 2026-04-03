import serial

ser = serial.Serial('/dev/tty.usbmodem101', 115200)
print('Connected to: ' + ser.name)

def send(cmd):
    ser.write((cmd + '\n').encode())
    response = ser.readline().decode().strip()
    print(f'Pico says: {response}')

print('MILO WRIST CONTROL')
print('w = pitch up')
print('s = pitch down')
print('q = roll left')
print('e = roll right')
print('a = yaw clockwise')
print('d = yaw anticlockwise')
print('l = limit test')
print('x = stop all')
print('v = pin17 test')
print('z = stepper test')
print('quit = exit')

while True:
    selection = input('\nENTER COMMAND: ')
    
    if selection == 'quit':
        send('x')
        print('Exiting')
        ser.close()
        break
    
    if selection in ['w', 's', 'q', 'e', 'a', 'd', 'x', 'z', 'v', 'l']:
        send(selection)
        print(f'Sent: {selection}')
    else:
        print('Invalid command')