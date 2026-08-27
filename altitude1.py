import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw, VelocityNedYaw

async def print_altitude(drone):
    """Prints the altitude when it changes"""

    async for position in drone.telemetry.position():
        altitude = (round(position.relative_altitude_m , 2))
        print(f"Altitude: {altitude}")

async def run():
    global takeoff_altitude
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Connecting to drone...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected successfully!")
            break
    
    await print_altitude(drone)


asyncio.run(run())
