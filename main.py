import time
import can
import keyboard

COM_PORT = 'COM4'

MOTOR_ID = 1
COMMAND_CAN_ID = 0x140 + MOTOR_ID

BITRATE = 1000000


MOVE_SPEED = 5000 #3000

POSITION_INCREMENT = 0.4 #0.4

MIN_POS = -90
MAX_POS = 90

UPDATE_TIME = 0.02 #0.02


# CONNECT

bus = can.interface.Bus(
    channel=COM_PORT,
    interface='seeedstudio',
    bitrate=BITRATE
)

print("Connected")


# RELEASE BRAKE

brake_release = can.Message(
    arbitration_id=COMMAND_CAN_ID,
    data=[0x77,0,0,0,0,0,0,0],
    is_extended_id=False
)

bus.send(brake_release)

print("Brake released")

time.sleep(1)

# TARGET POSITION
target_position = 0


# SEND POSITION COMMAND

def send_position(position_deg):

    angle_units = int(position_deg * 100)

    angle_bytes = angle_units.to_bytes(
        4,
        byteorder='little',
        signed=True
    )

    speed_bytes = int(MOVE_SPEED).to_bytes(
        2,
        byteorder='little',
        signed=False
    )

    msg = can.Message(
        arbitration_id=COMMAND_CAN_ID,
        data=[
            0xA4,
            speed_bytes[0],
            speed_bytes[1],
            0x00,
            angle_bytes[0],
            angle_bytes[1],
            angle_bytes[2],
            angle_bytes[3]
        ],
        is_extended_id=False
    )

    bus.send(msg)


# MAIN LOOP
print("\nControls:")
print("Hold F = Forward")
print("Hold R = Reverse")
print("Q = Quit\n")

try:

    while True:
        moved = False

        # FORWARD
        if keyboard.is_pressed('f'):
            target_position += POSITION_INCREMENT
            target_position = min(
                target_position,
                MAX_POS
            )

            send_position(target_position)
            moved = True

        # REVERSE
        elif keyboard.is_pressed('r'):
            target_position -= POSITION_INCREMENT
            target_position = max(
                target_position,
                MIN_POS
            )

            send_position(target_position)
            moved = True

        # HOLD CURRENT POSITION
        if not moved:
            send_position(target_position)

        # QUIT
        if keyboard.is_pressed('q'):
            print("Quitting")
            break

        time.sleep(UPDATE_TIME)

except KeyboardInterrupt:
    pass

finally:
    try:
        bus.shutdown()
    except:
        pass

    print("Shutdown complete")