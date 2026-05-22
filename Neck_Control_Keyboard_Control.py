import time
import can
import keyboard

COM_PORT = 'COM4'

BITRATE = 1000000

#Motor IDs

PITCH_ID = 1
YAW_ID   = 2
ROLL_ID  = 3

# Command IDs

PITCH_CAN = 0x140 + PITCH_ID
YAW_CAN   = 0x140 + YAW_ID
ROLL_CAN  = 0x140 + ROLL_ID

#Initial Settings

MOVE_SPEED = 1500
POSITION_INCREMENT = 0.3

#Position Targets

pitch_target = 0
yaw_target = 0
roll_target = 0

#Connect to CAN

bus = can.interface.Bus(
    channel=COM_PORT,
    interface='seeedstudio',
    bitrate=BITRATE
)

print("Connected")

#Release Motor Brakes
def release_brake(can_id):

    msg = can.Message(
        arbitration_id=can_id,
        data=[0x77,0,0,0,0,0,0,0],
        is_extended_id=False
    )

    bus.send(msg)

release_brake(PITCH_CAN)
release_brake(YAW_CAN)
release_brake(ROLL_CAN)

time.sleep(1)

#Send Position Function
def send_position(can_id, position_deg):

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
        arbitration_id=can_id,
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

#Keyboard Controls
print("\nControls:")
print("W/S = Pitch")
print("A/D = Yaw")
print("Q/E = Roll")
print("X = Quit\n")

try:

    while True:

       #Pitch

        if keyboard.is_pressed('w'):
            pitch_target += POSITION_INCREMENT
        elif keyboard.is_pressed('s'):
            pitch_target -= POSITION_INCREMENT

        #Yaw

        if keyboard.is_pressed('a'):

            yaw_target += POSITION_INCREMENT

        elif keyboard.is_pressed('d'):

            yaw_target -= POSITION_INCREMENT

        # -----------------------------------------
        # ROLL
        # -----------------------------------------

        if keyboard.is_pressed('q'):

            roll_target += POSITION_INCREMENT

        elif keyboard.is_pressed('e'):

            roll_target -= POSITION_INCREMENT

        # -----------------------------------------
        # SEND ALL MOTORS
        # -----------------------------------------

        send_position(PITCH_CAN, pitch_target)
        send_position(YAW_CAN, yaw_target)
        send_position(ROLL_CAN, roll_target)

        # -----------------------------------------
        # QUIT
        # -----------------------------------------

        if keyboard.is_pressed('x'):

            break

        time.sleep(0.02)

except KeyboardInterrupt:
    pass

finally:

    try:
        bus.shutdown()
    except:
        pass

    print("Shutdown complete")