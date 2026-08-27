# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT
import numpy as np
import cv2
from picamera2 import Picamera2
import os
import time
import smbus
import board
import datetime
import asyncio
import pigpio
from mavsdk import System
from mavsdk.mission import (MissionItem, MissionPlan)
from mavsdk.telemetry import FlightMode
from mavsdk.offboard import OffboardError, PositionNedYaw, VelocityNedYaw
import adafruit_bmp3xx
import RPi.GPIO as GPIO 

target_latitude = 40.14263155
target_longitude = 139.987633
target_altitude = 3.0

picam2 = Picamera2()
sleep = lambda x:time.sleep(x)

timedata = datetime.datetime.now()
filename = 'log_box_3/sample_'+timedata.strftime('%Y%m%d_%H%M%S') + '.csv'
file = open(filename, 'a', encoding='UTF-8')

GPIO.setmode(GPIO.BCM)  
GPIO.setup(16,GPIO.OUT) 

channel = 1
bus = smbus.SMBus(channel)
now = 0

sk = 0
GtoM = 0
altgnd = 0
altitude = 0
start_timer = 11
start_flag = 0
sequence = 0
start_time = 0.0
acc_x,acc_y,acc_z = 0,0,0
latitude = 0
longitude = 0
nichromestatus = 0
armstatus = 0
is_armable = 0
sk_g=0
width=352
height=288
fps=15
area_threshold=1/3  
area_threshold_n=1/6    
camera_stage=0
start=1
sequence =0
search=0
val=0
camera_x=0
camera_y=0

drone = System()

#nicrom
pwm_pin = 19
duty = 1.3 #%
freq = 500
pi = pigpio.pi()
pi.hardware_PWM(pwm_pin, freq, 0)

async def print_altitude(drone):
    """Prints the altitude when it changes"""

    async for position in drone.telemetry.position():
        altitude = round(position.relative_altitude_m , 2)
        if altitude != target_altitude:
            print(f"Altitude: {altitude}")
            up_altitude = (target_altitude - altitude)/10
            if up_altitude > 0:
                print(f"Ascending {up_altitude} meters")
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, -up_altitude, 0.0))
                await asyncio.sleep(1)
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
                await asyncio.sleep(1)
            elif up_altitude < 0:
                print(f"Descending {abs(up_altitude)} meters")
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, -up_altitude, 0.0))
                await asyncio.sleep(1)
                await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
                await asyncio.sleep(1)
            else:
                print("Maintaining altitude")
        break

async def left():
    north_speed = 0   # m/s
    east_speed = -0.5
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(1)


async def right():
    north_speed = 0   # m/s
    east_speed = 0.5
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(1)

async def back():
    north_speed = -0.5   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(1)

async def go_ahead():
    north_speed = 0.5   # m/s
    east_speed = 0.0
    down_speed = 0.0   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees

    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(1)

async def down():
    north_speed = 0.0   # m/s
    east_speed = 0.0
    down_speed = 0.5   # 0 means maintain altitude
    yaw = 0.0          # heading in degrees
    await drone.offboard.set_velocity_ned(VelocityNedYaw(
        north_speed,
        east_speed,
        down_speed,
        yaw
    ))
    await asyncio.sleep(1)
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(1)

async def search_xy():
    if search in [1, 7, 8, 9]:
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0,1.0,0.0,0.0))
        await asyncio.sleep(1)
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
        await asyncio.sleep(1)
    elif search in [2, 10, 11, 12]:
        await drone.offboard.set_velocity_ned(VelocityNedYaw(1.0,0.0,0.0,0.0))
        await asyncio.sleep(1)
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
        await asyncio.sleep(1)
    elif search in [3, 4, 13, 14, 15]:
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0,-1.0,0.0,0.0))
        await asyncio.sleep(1)
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
        await asyncio.sleep(1)
    elif search in [5, 6]:
        await drone.offboard.set_velocity_ned(VelocityNedYaw(-1.0,0.0,0.0,0.0))
        await asyncio.sleep(1)
        await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
        await asyncio.sleep(1)
    else:
        print("search stop")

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

async def init():
    global drone
    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break


def define_time_now():
    global now
    now = time.time()

def u2s(unsigneddata):
    if unsigneddata & (0x01 << 15) :
        return -1 * ((unsigneddata ^ 0xffff) + 1)
    return unsigneddata

def setupicm42670():
    bus.write_byte_data(0x68, 0x1F, 0x0F)
    time.sleep(0.1)
    bus.write_byte_data(0x68, 0x07, 0x00)
    time.sleep(0.1)

def readAccel():
    #readAccel
    global acc_x,acc_y,acc_z
    global data
    data=bus.read_i2c_block_data(0x68,0x0B,6)
    acc_x    = (16.0 / 0x8000) * u2s(data[0] << 8 | data[1])
    acc_y    = (16.0 / 0x8000) * u2s(data[2] << 8 | data[3])
    acc_z    = (16.0 / 0x8000) * u2s(data[4] << 8 | data[5])

def setlog():
    file.write("time"+",")
    file.write("sk"+",")
    file.write("altitude"+",")
    file.write("GtoM"+",")
    file.flush()
    file.write("acc_x"+",")
    file.write("acc_y"+",")
    file.write("acc_z"+",")
    file.write("start_flag"+",")
    file.write("nichromestatus"+",")
    file.flush()
    file.write("armstatus"+",")
    file.write("latitude"+",")
    file.write("longitude"+",")
    file.write("sk_g"+",")
    file.flush()
    file.write("camera_x"+",")
    file.write("camera_y"+",")
    file.write("search"+",")
    file.write("sequence"+",")
    file.write("\r")
    file.flush()


def writelog():
    file.write(str(time.perf_counter()-start_time)+",")
    file.write(str(sk)+",")
    file.write(str(altitude)+",")
    file.write(str(GtoM)+",")
    file.flush()
    file.write(str(acc_x)+",")
    file.write(str(acc_y)+",")
    file.write(str(acc_z)+",")
    file.write(str(start_flag)+",")
    file.flush()
    file.write(str(nichromestatus)+",")
    file.write(str(armstatus)+",")
    file.write(str(latitude)+",")
    file.write(str(longitude)+",")
    file.write(str(sk_g)+",")
    file.flush()
    if val==1:
        if center_x>=(int)(width/3) and center_x<=(int)((width/3)*2):
            file.write("center_x"+",")
        elif center_x<(int)(width/3) and center_x>=0:
            file.write("left"+",")
        elif center_x>(int)((width/3)*2) and center_x<=width:
            file.write("right"+",")
        if center_y>=(int)(height/3) and center_y<=(int)((height/3)*2):
            file.write("center_y"+",")
        elif center_y<(int)(height/3) and center_y>=0:
            file.write("go ahead"+",")
        elif center_y>(int)((height/3)*2) and center_y<=height:
            file.write("back"+",")
    else:
        file.write("search"+",")
    file.write(str(search)+",")
    file.flush()
    

    if sequence == 0:
        file.write("rising_detect"+",")
    elif sequence == 1:
        file.write("falling_detect"+",")
    elif sequence == 2:
        file.write("standby"+",")
    elif sequence == 3:
        file.write("connect_flight_controller"+",")
    elif sequence == 4:
        file.write("fly_gps"+",")
    elif sequence == 5:
        file.write("fly_camera"+",")
    elif sequence == 6:
        file.write("landing"+",")
    elif sequence == 7:
        file.write("goal"+",")
    else:
        file.write("error"+",")
    file.write("\r")
    file.flush()

    print(f"sk: {sk}, altitude: {altitude}, GtoM: {GtoM}, acc_x: {acc_x}, acc_y: {acc_y}, acc_z: {acc_z}, start_flag: {start_flag}, nichromestatus: {nichromestatus}, armstatus: {armstatus}, latitude: {latitude}, longitude: {longitude} ,sequence: {sequence}")
    sleep(0.5)

# I2C setup
i2c = board.I2C()  # uses board.SCL and board.SDA
bmp = adafruit_bmp3xx.BMP3XX_I2C(i2c,0x76)

bmp.device_address = 0x76
bmp.pressure_oversampling = 8
bmp.temperature_oversampling = 2



def kijunhyoko():
    global altgnd
    for i in range(1000):
        print(f"i: {i}")
        if i > 49:
            altitude = bmp.altitude
            altgnd += altitude
    altgnd /= 950

"""--------------------------制御----------------------------"""
def camera_start():
    global width,height,fps,sk_g,camera_stage,center_x,center_y,val,search,sk,start,sequence,altitude,target
    writelog()
    os.system("v4l2-ctl --set-ctrl wide_dynamic_range=1 -d /dev/v4l-subdev0")
    print("Setting HDR to ON")

    picam2.configure(picam2.create_preview_configuration(
        main={"format": 'XRGB8888', "size": (width, height)}
    ))
    picam2.start()
    try:
        while True:
            frame = picam2.capture_array()
            mask = red_detect(frame)

            
            cv2.imshow("mask", mask)
            cv2.imshow("frame", frame)
            cv2.waitKey(1)
            
            if start==1:
                start_time = time.time()
                start+= 1
                
            if mask is not None and frame is not None:
                if time.time() - start_time > 10:
                    print("Camera is ready")
                    sequence = 1
                    writelog()
                    break  
    except KeyboardInterrupt:
            print("KeyboardInterrupt received")

def rising_detect(): #zyouzyoukenti
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM > 2: #GtoM = koudo honnbann 10m
        print('rising_detect')
        sequence = 1
        
def falling_detect(): #rakkakenti honnbann 3m
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM < 0.5:
        print('falling_detect')
        sequence = 2

def standby():
    global start_flag, start_timer, sequence, nichromestatus
    print('standby')
    readAccel()
    if start_flag >= start_timer:
        print("communication device connected")
        time.sleep(5) 
        GPIO.output(16,GPIO.LOW)
        GPIO.cleanup()

        nichromestatus = 1
        print("wait nichrome")
        time.sleep(5)
        print("heat nichrome")
        pi.hardware_PWM(pwm_pin, freq, int((duty/100)*1000000))
        time.sleep(5)
        print("cancel nichrome")
        pi.hardware_PWM(pwm_pin, freq, 0)
        time.sleep(5)
        pi.stop()
        
        print('fly start')
        writelog()
        sequence = 3
    elif acc_y < 0.4 and acc_y > -0.4 and acc_z < -0.8:
        start_flag += 1
        flying_countdown = start_timer-start_flag
        print(f'{flying_countdown} seconds before flying...')
    else:
        start_flag = 0
        print('wait for standby position')
    sleep(0.9)

async def connect_flight_controller():
    global sequence,drone, armstatus

    drone = System()
    await drone.connect(system_address="serial:///dev/ttyAMA0:57600")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"-- Connected to drone!")
            break

    # check is arming
    armstatus = 0
    async for health in drone.telemetry.health():
        print(f"is armable: {health.is_armable}")
        if health.is_armable:
            print("arm enable")
            armstatus += 1
            if armstatus >= 15:
                break
        else:
            armstatus = 0
        writelog()
        asyncio.sleep(1)
           

    sequence = 4

async def fly_gps():
    global sequence
    print('drivemag ')
    mission_items = []
    mission_items.append(MissionItem(target_latitude,
                                     target_longitude,
                                     target_altitude,
                                     0.5,
                                     True,
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.CameraAction.NONE,
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     float('nan'),
                                     MissionItem.VehicleAction.NONE))

    mission_plan = MissionPlan(mission_items)

    await drone.mission.set_return_to_launch_after_mission(False)

    print("-- Uploading mission")
    await drone.mission.upload_mission(mission_plan)
    
    print("Waiting for drone to have a global position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("-- Global position estimate OK")
            break
    """
    async for position in drone.telemetry.position():
        print(position)
        initial_latitude = position.latitude_deg
        initial_longitude = position.longitude_deg
        print(f"latitude: {initial_latitude} longitude: {initial_longitude}")
        break
    """
    print("-- Arming")
    await drone.action.arm()
    

    print("-- Starting mission")
    await drone.mission.start_mission()

    is_loop = True
    while is_loop:
        #await print_is_mission(drone)
        #await print_flight_mode(drone)

        async for flight_mode in drone.telemetry.flight_mode():
            print(f"flight_mode: {flight_mode}")
            if flight_mode == FlightMode.HOLD:
                print("mission finished")
                sequence = 5
                is_loop = False
            break

        await asyncio.sleep(1)

async def fly_camera():
    global width,height,fps,sk_g,camera_stage,center_x,center_y,val,search,sk,start,sequence,altitude,target
    writelog()
    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    try:
        await drone.offboard.start()
    except OffboardError as e:
        print(f"Failed to start offboard mode: {e._result.result}")
        await drone.action.disarm()
        return

    print("Offboard mode started")
    writelog()
    await print_altitude(drone)
    writelog()

    while sk_g<1:
        
        sk+=1
        frame = picam2.capture_array()
        mask = red_detect(frame)
        cv2.imshow("mask", mask)
        cv2.imshow("frame", frame)
        cv2.waitKey(1)
        
        try:
            target=blob(mask)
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
                writelog()
                camera_stage+=1
                await asyncio.sleep(1)
                await print_altitude(drone)
                
            ############################################# right(x) #############################################
            elif center_x<(int)(width/3) and center_x>=0:
                cv2.putText(frame,'right',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("left")
                writelog()
                await left()
                await print_altitude(drone)
                search=0
            ############################################# left(x) #############################################
            elif center_x>(int)((width/3)*2) and center_x<=width:
                cv2.putText(frame,'left',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("right")
                writelog()
                await right()
                await print_altitude(drone)
                search=0
            ############################################# center(y) #############################################
            if center_y>=(int)(height/3) and center_y<=(int)((height/3)*2):
                cv2.putText(frame,'center',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                camera_stage+=1
                print("center_y")
                writelog()
                await asyncio.sleep(1)
                await print_altitude(drone)
            ############################################# back #############################################
            elif center_y<(int)(height/3) and center_y>=0:
                cv2.putText(frame,'back',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("go ahead")
                writelog()
                await go_ahead()
                await print_altitude(drone)
                search=0
            ############################################# go ahead #############################################
            elif center_y>(int)((height/3)*2) and center_y<=height:
                cv2.putText(frame,'go ahead',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                print("back")
                writelog()
                await back()
                await print_altitude(drone)
                search=0
            ############################################ nowhere ############################################
        else:
            cv2.putText(frame,'search',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)                
            print("search")
            search+=1
            writelog()
            await search_xy()
            await print_altitude(drone)

            if search == 16:
                sk_g = 1

        if camera_stage==2:
            sk_g+=1
        elif camera_stage==1:
            search=0
            camera_stage=0
        else:
            camera_stage=0
            
    print("camera end")
    picam2.stop()
    cv2.destroyAllWindows()

    os.system("v4l2-ctl --set-ctrl wide_dynamic_range=0 -d /dev/v4l-subdev0")
    print("Setting HDR to OFF")

    sequence = 6

async def landing():
    global sequence, GtoM, altitude
    print('landing...')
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

    sequence = 7

def goal():
    global sequence
    print('goal!')
    sleep(1)

async def get_gps():
    global drone, latitude, longitude
    async for position in drone.telemetry.position():
        latitude = position.latitude_deg
        longitude = position.longitude_deg
        #print(f"latitude: {latitude} longitude: {longitude}")
        break

def error():
    global sequence
    print('error')
    sleep(1)

async def main():
    global sk, sequence

    await init()
    while True:
        try:
            sk += 1
            readAccel()
            if(sequence == 0):
                rising_detect()
            elif(sequence == 1):
                falling_detect()
            elif(sequence == 2):
                standby()
            elif(sequence == 3):
                await connect_flight_controller()
            elif(sequence == 4):
                await fly_gps()
            elif(sequence == 5):
                await fly_camera()
            elif(sequence == 6):    
                await landing()
            elif(sequence == 7):
                goal()
            else:
                error()
            await get_gps()
            writelog()
        except KeyboardInterrupt:
            print('Program STOP....')
            pi.stop() 
            break


if __name__ == "__main__":
    print("communication device disconnected") 
    GPIO.output(16,GPIO.HIGH)
    camera_start()
    setupicm42670()
    readAccel()
    start_time = time.perf_counter()
    define_time_now()
    setlog()
    kijunhyoko()
    asyncio.run(main())
