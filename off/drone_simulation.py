import numpy as np
import cv2
from picamera2 import Picamera2
from libcamera import controls
import os
import time
import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw, VelocityNedYaw


picam2 = Picamera2()
sleep = lambda x:time.sleep(x)
sk=0
sk_g=0
sequence=1
width=352
height=288
fps=15
area_threshold=1/3  
area_threshold_n=1/6    
camera_stage=1

os.system("v4l2-ctl --set-ctrl wide_dynamic_range=1 -d /dev/v4l-subdev0")
print("Setting HDR to ON")

picam2.configure(picam2.create_preview_configuration(main={"format": 'XRGB8888', "size": (width, height)}))
picam2.start()

#picam2.set_controls({"AfMode": controls.AfModeEnum.Continuous, "AfSpeed": controls.AfSpeedEnum.Fast})

async def run():
    global takeoff_altitude , drone
    drone = System()
    await drone.connect(system_address="udp://:14540")
#"serial:///dev/ttyAMA0:57600"
    print("Connecting to drone...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected successfully!")
            break

    # Wait until the drone is ready
    #print("Waiting for drone to be ready...")
    #async for health in drone.telemetry.health():
        #if health.is_global_position_ok and health.is_home_position_ok:
            #print("Drone is ready")
            #break

    # Arm the drone
    print("Arming the drone")
    await drone.action.arm()

    # Takeoff
    takeoff_altitude = 4.0  # meters
    print(f"Taking off to {takeoff_altitude} meters")
    await drone.action.set_takeoff_altitude(takeoff_altitude)
    await drone.action.takeoff()
    await asyncio.sleep(8)

async def left():
 # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0   # m/s
    east_speed = -1.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("Moving north")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)

async def right():
 # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0   # m/s
    east_speed = 1.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("Moving north")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)

async def back():
 # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = -1.0   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("Moving north")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)

async def go_ahead():
 # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 1.0   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("Moving north")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)

async def down():
 # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0.0   # m/s
    east_speed = 0.0
    down_speed = 1.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("Moving north")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)

async def land():
    print("-- Landing")
    await drone.action.land()
    await asyncio.sleep(10)

def main():
    asyncio.run(run())
    while True:
        sequence = int(input('sequence = '))
        if sequence == 1:
            asyncio.run(left())
        elif sequence == 2:
            asyncio.run(right())
        elif sequence == 3:
            asyncio.run(back())
        elif sequence == 4:
            asyncio.run(go_ahead())
        elif sequence == 5:
            asyncio.run(down())
        elif sequence == 8:
            asyncio.run(land())
            break

if __name__ == "__main__":
    main()

