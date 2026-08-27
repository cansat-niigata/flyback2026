import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw, VelocityNedYaw

async def print_altitude(drone):
    """Prints the altitude when it changes"""

    async for position in drone.telemetry.position():
        altitude = round(position.relative_altitude_m , 2)
        if altitude != takeoff_altitude:
            print(f"Altitude: {altitude}")
            up_altitude = takeoff_altitude - altitude
            if up_altitude > 0:
                print(f"Ascending {up_altitude} meters")
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, -up_altitude, 0.0))
                await asyncio.sleep(1)
            elif up_altitude < 0:
                print(f"Descending {abs(up_altitude)} meters")
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, -up_altitude, 0.0))
                await asyncio.sleep(1)
            else:
                print("Maintaining altitude")
        break
                


async def run():
    global takeoff_altitude
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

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
    takeoff_altitude = 2.0  # meters
    print(f"Taking off to {takeoff_altitude} meters")
    await drone.action.set_takeoff_altitude(takeoff_altitude)
    await drone.action.takeoff()
    await asyncio.sleep(15)

    await print_altitude(drone)

    # Send initial setpoint before starting offboard mode
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))

    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")
    await print_altitude(drone)

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0.5   # m/s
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
    await asyncio.sleep(3)
    await print_altitude(drone)
    print("Hold")
    #await drone.offboard.set_position_ned(PositionNedYaw(1.0, 0.0, -takeoff_altitude, 0.0))
    await drone.action.hold()
    await asyncio.sleep(10)
    await print_altitude(drone)

    # ------------------------------
    # ② Move east at 1.5 m/s
    # ------------------------------
    print("Moving west")

    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0,0.5,0.0,0.0))
    await asyncio.sleep(2)
    await print_altitude(drone)
    print("Hold")
    #await drone.offboard.set_position_ned(PositionNedYaw(0.0, -1.0, -takeoff_altitude, 0.0))
    await drone.action.hold()
    await asyncio.sleep(10)
    await print_altitude(drone)

    # Stop offboard mode
    try:
        await drone.offboard.stop()
    except OffboardError as error:
        print(f"Stopping offboard mode failed with error code: {error._result.result}")


    # Land
    print("Landing")
    await drone.action.land()

asyncio.run(run())
