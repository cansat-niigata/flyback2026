import asyncio

from mavsdk import System

takeoff_altitude = 2.0

async def run():
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break  
    
    print("-- Arming")
    await drone.action.arm()
    
    await drone.action.set_takeoff_altitude(takeoff_altitude)
    print("-- Taking off")
    await drone.action.takeoff()
    
    await asyncio.sleep(10)

    print("-- Landing")
    await drone.action.land()
    try:
        async for in_air in drone.telemetry.in_air():
            if not in_air:
                print("landed")
                break
            await asyncio.sleep(1)
    except Exception as e:
        print(f"Error during landing: {e}")
        # Handle the exception (e.g., log it, retry, etc.)
    await drone.action.kill()
    await asyncio.sleep(5)
    

if __name__ == "__main__":
    # Run the asyncio loop
    asyncio.run(run())