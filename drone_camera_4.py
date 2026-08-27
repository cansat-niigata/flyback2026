import numpy as np
import cv2
from picamera2 import Picamera2
from libcamera import controls
import os
import time
import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw, VelocityNedYaw
import datetime

picam2 = Picamera2()
sleep = lambda x:time.sleep(x)
sk=0
sk_g=0
width=352
height=288
fps=15
area_threshold=1/3  
area_threshold_n=1/6    
camera_stage=0

os.system("v4l2-ctl --set-ctrl wide_dynamic_range=1 -d /dev/v4l-subdev0")
print("Setting HDR to ON")

picam2.configure(picam2.create_preview_configuration(main={"format": 'XRGB8888', "size": (width, height)}))
picam2.start()
capture = cv2.VideoCapture(0)

drone = System()
takeoff_altitude = 2.0

timedata = datetime.datetime.now()
filename = 'log_box_2/log_' + timedata.strftime('%Y%m%d_%H%M%S') + '.csv'
file = open(filename, 'a', encoding='UTF-8')

camera_x=0
camera_y=0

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

async def left():

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0   # m/s
    east_speed = -0.5
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("left")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.action.hold()


async def right():

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0   # m/s
    east_speed = 0.5
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("right")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.action.hold()

async def back():

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = -0.5   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("back")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.action.hold()

async def go_ahead():

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0.5   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("go ahead")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.action.hold()

async def down():

    # ------------------------------
    # ① Move north at 2 m/s
    # ------------------------------
    north_speed = 0.0   # m/s
    east_speed = 0.0
    down_speed = 0.5   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    print("down")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.action.hold()

async def land():
    print("Land")
    await drone.action.land()
    await asyncio.sleep(10)

def red_detect(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv_min = np.array([0, 200, 132])
    hsv_max = np.array([1, 255, 255])
    mask1 = cv2.inRange(hsv, hsv_min, hsv_max)

    hsv_min = np.array([163, 200, 75])
    hsv_max = np.array([179, 255, 255])
    mask2 = cv2.inRange(hsv, hsv_min, hsv_max)

    return mask1+mask2


def blob(binary_img):
    label=cv2.connectedComponentsWithStats(binary_img)
    
    n = label[0] - 1
    data = np.delete(label[2], 0, 0)
    center = np.delete(label[3], 0, 0)
    maxblob = {}
    try:
        max_index = np.argmax(data[:, 4])
        maxblob["upper_left"] = (data[:, 0][max_index], data[:, 1][max_index]) 
        maxblob["width"] = data[:, 2][max_index]  
        maxblob["height"] = data[:, 3][max_index]  
        maxblob["area"] = data[:, 4][max_index]  
        maxblob["center"] = center[max_index]  
    except Exception as e:
        print(e)
    
    return maxblob

def setlog():
    file.write("sk"+",")
    file.write("sk_g"+",")
    file.write("camera_x"+",")
    file.write("camera_y"+",")

def writelog():
    file.write(str(sk)+",")
    file.write(str(sk_g)+",")
    if val==1:
        if center_x>=(int)(width/3) and center_x<=(int)((width/3)*2):
            file.write("center_x"+",")
        elif center_x<(int)(width/3) and center_x>=0:
            file.write("right"+",")
        elif center_x>(int)((width/3)*2) and center_x<=width:
            file.write("left"+",")
        if center_y>=(int)(height/3) and center_y<=(int)((height/3)*2):
            file.write("center_y"+",")
        elif center_y<(int)(height/3) and center_y>=0:
            file.write("go ahead"+",")
        elif center_y>(int)((height/3)*2) and center_y<=height:
            file.write("back"+",")
    else:
        file.write("search"+",")

async def run():
    global width,height,fps,sk_g,camera_stage,center_x,center_y,val,sk
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")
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
    print(f"Taking off to {takeoff_altitude} meters")
    await drone.action.set_takeoff_altitude(takeoff_altitude)
    await drone.action.takeoff()
    await asyncio.sleep(8)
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

    #print("Move forward at 2 m/s")
    #await drone.offboard.set_velocity_ned(VelocityNedYaw(2,0,0,0))
    #await asyncio.sleep(1)
    #await drone.offboard.set_velocity_ned(VelocityNedYaw(0,0,0,0))
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -takeoff_altitude, 0.0))
    os.system("v4l2-ctl --set-ctrl wide_dynamic_range=1 -d /dev/v4l-subdev0")
    print("Setting HDR to ON")

    capture = cv2.VideoCapture(0)
    await print_altitude(drone)

    # ------------------------------
    # camera_x
    # ------------------------------
    while sk_g<3:
        sk+=1
        frame = picam2.capture_array()
        #frame = flip_camera(frame)
        mask=cv2.medianBlur(frame,5)
        mask=red_detect(frame)
        target=blob(mask) 
        cv2.imshow("mask", mask)

        try:
            center_x=int(target["center"][0])
            center_y=int(target["center"][1])
            if target["area"]<2:
                val=0
            else:
                val=1
        except Exception as e:
            val=0
            print(e)
            
        if val==1:
            cv2.circle(frame, (center_x, center_y), 18, (0, 200, 0),thickness=2, lineType=cv2.LINE_AA)
            cv2.circle(frame, (center_x, center_y), 12, (0, 200, 0),thickness=1, lineType=cv2.LINE_AA)
            cv2.line(frame,(center_x,center_y-18),(center_x,center_y+18),(0,200,0),1)
            cv2.line(frame,(center_x-18,center_y),(center_x+18,center_y),(0,200,0),1)
            cv2.putText(frame,'PURLE',(center_x-14, center_y-25),cv2.FONT_HERSHEY_PLAIN,1.0,(255,255,255),lineType=cv2.LINE_AA)
            cv2.putText(mask,'(x,y)=('+str(center_x)+','+str(center_y)+')',(10,70),cv2.FONT_HERSHEY_PLAIN,1.2,(255,255,255),lineType=cv2.LINE_AA)
            cv2.line(frame,((int)(width/3),0),((int)(width/3),height),(0,0,0),3) 
            cv2.line(frame,((int)((width/3)*2),0),((int)((width/3)*2),height),(0,0,0),3) 
            cv2.putText(frame,'CAM_window',(10,20),cv2.FONT_HERSHEY_PLAIN,1.0,(255,255,255),lineType=cv2.LINE_AA)
            cv2.putText(frame,'state:',(10,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
            ############################################# center(x) #############################################
            if center_x>=(int)(width/3) and center_x<=(int)((width/3)*2):
                cv2.putText(frame,'center',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("center_x")
                camera_stage+=1
                await asyncio.sleep(3)
                await print_altitude(drone)
                
            ############################################# right(x) #############################################
            elif center_x<(int)(width/3) and center_x>=0:
                cv2.putText(frame,'right',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("right")
                await right()
                await asyncio.sleep(3)
                await print_altitude(drone)
                
            ############################################# left(x) #############################################
            elif center_x>(int)((width/3)*2) and center_x<=width:
                cv2.putText(frame,'left',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("left")
                await left()
                await asyncio.sleep(3)
                await print_altitude(drone)

            ############################################# center(y) #############################################
            if center_y>=(int)(height/3) and center_y<=(int)((height/3)*2):
                cv2.putText(frame,'center',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                camera_stage+=1
                print("center_y")
                await asyncio.sleep(3)
                await print_altitude(drone)
            ############################################# go ahead #############################################
            elif center_y<(int)(height/3) and center_y>=0:
                cv2.putText(frame,'go ahead',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("go ahead")
                await go_ahead()
                await asyncio.sleep(3)
                await print_altitude(drone)
            ############################################# back #############################################
            elif center_y>(int)((height/3)*2) and center_y<=height:
                cv2.putText(frame,'back',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("back")
                await back()
                await asyncio.sleep(3)
                await print_altitude(drone)
            ############################################ nowhere ############################################
        else:
            cv2.putText(frame,'search',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)                
            print("search")
            search+=1
            await print_altitude(drone)

            if search == 10:
                sk_g = 3
        
        writelog()

        if camera_stage==2:
            sk_g+=1
            camera_stage=0
            search=0
        else:
            camera_stage=0
            search=0

    
    print("camera end")
    cv2.imshow('frame',frame)
    capture.release()
    picam2.stop()
    cv2.destroyAllWindows()

    os.system("v4l2-ctl --set-ctrl wide_dynamic_range=0 -d /dev/v4l-subdev0")
    print("Setting HDR to OFF")
    
    await land()
    print("land")

def main():
    asyncio.run(run())

if __name__ == "__main__":
    setlog()
    main()
    

