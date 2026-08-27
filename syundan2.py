# SPDX-FileCopyrightText: 2021 ladyada for Adafruit Industries
# SPDX-License-Identifier: MIT

import time
import smbus
import board
import datetime
import asyncio
import pigpio
from mavsdk import System
from mavsdk.mission import (MissionItem, MissionPlan)
from mavsdk.telemetry import FlightMode
import adafruit_bmp3xx
import RPi.GPIO as GPIO 


sleep = lambda x:time.sleep(x)

timedata = datetime.datetime.now()
filename = 'log_box_3/log_'+timedata.strftime('%Y%m%d_%H%M%S') + '.csv'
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
start_timer = 10
start_flag = 0
sequence = 0
start_time = 0.0
acc_x,acc_y,acc_z = 0,0,0
latitude = 0
longitude = 0
nichromestatus = 0
armstatus = 0
is_armable = 0

#nicrom
pwm_pin = 19
duty = 1.3 #%
freq = 500
pi = pigpio.pi()
pi.hardware_PWM(pwm_pin, freq, 0)


# --- ここから追加 ---

STATUS_FILE = '/home/pi/syundan.txt'
def save_status(seq):
    """現在のsequenceをファイルに保存する"""
    with open(STATUS_FILE, 'w') as f:
        f.write(str(seq))

def load_status():
    """保存されたsequenceを読み込む。ファイルがなければ0を返す"""
    #load_status=int(input("load_status (yes = 1, no = 0): "))
    #if load_status == 1:
    try:
        with open(STATUS_FILE, 'r') as f:
            return int(f.read().strip())
    except Exception:
        return 0
    #else:
        return 0
# --- ここまで追加 ---    

async def init():# 47行目から続く既存のコード
    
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
    #bus.write_i2c_block_data(0x68, 0x06, [0x01])
    #time.sleep(0.1)
    #bus.write_i2c_block_data(0x68, 0x0F, [0x02])
    #time.sleep(0.1)
    #bus.write_i2c_block_data(0x0C,0x31,[0x02])
    #time.sleep(0.1)

def readAccel():
    #readAccel
    global acc_x,acc_y,acc_z
    global data
    data=bus.read_i2c_block_data(0x68,0x0B,6)
    acc_x    = (16.0 / 0x8000) * u2s(data[0] << 8 | data[1])
    acc_y    = (16.0 / 0x8000) * u2s(data[2] << 8 | data[3])
    acc_z    = (16.0 / 0x8000) * u2s(data[4] << 8 | data[5])

#def readGyro():
    #global gyro_x,gyro_y,gyro_z
    #data =bus.read_i2c_block_data(0x68,0x25,)
    #gyro_x = (250 / 0x8000) * u2s(data[6]<<8|data[7])
    #gyro_y = (250 / 0x8000) * u2s(data[8]<<8|data[9])
    #gyro_z = (250 / 0x8000) * u2s(data[10]<<8|data[11])
    #temperature = (u2s(data[12] << 8 | data[13])-4040)/340+29.0

#def readCompass():
    #readCompass
    #global magX, magY, magZ
    #st1=bus.read_i2c_block_data(0x0C,0x10,1)
    #if(st1[0] & 0x01)==0x01:
        #data =bus.read_i2c_block_data(0x0C,0x11,8)
        #st2=data[7]
        #if(st2 & 0x08)!=0x08:
            #magX = (4912/0x8000)*u2s(data[1]<<8|data[0])
            #magY = (4912/0x8000)*u2s(data[3]<<8|data[2])
            #magZ = (4912/0x8000)*u2s(data[5]<<8|data[4])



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
        file.write("landing"+",")
    elif sequence == 6:
        file.write("goal"+",")
    else:
        file.write("error"+",")
    file.write("\r")
    file.flush()

    print(f"sk: {sk}, altitude: {altitude}, GtoM: {GtoM}, acc_x: {acc_x}, acc_y: {acc_y}, acc_z: {acc_z}, start_flag: {start_flag}, nichromestatus: {nichromestatus}, armstatus: {armstatus}, latitude: {latitude}, longitude: {longitude} sequence: {sequence}")
    sleep(0.5)

# I2C setup
i2c = board.I2C()  # uses board.SCL and board.SDA
# i2c = board.STEMMA_I2C()  # For using the built-in STEMMA QT connector on a microcontroller
bmp = adafruit_bmp3xx.BMP3XX_I2C(i2c,0x76)

# SPI setup
# from digitalio import DigitalInOut, Direction
# spi = board.SPI()
# cs = DigitalInOut(board.D5)
# bmp = adafruit_bmp3xx.BMP3XX_SPI(spi, cs)
bmp.device_address = 0x76
bmp.pressure_oversampling = 8
bmp.temperature_oversampling = 2

def set_initial_pressure():
    print('set initial pressure')
    tmp = 0
    for i in range(10):
        tmp+=bmp.pressure
        #time.sleep(0.2)
    bmp.sea_level_pressure = tmp/10
    print(f"initial_pressure: {bmp.sea_level_pressure}")

''''
f = open("data.csv",mode='w')
f.write("time,pressure,altitude\n")
start_time = time.perf_counter()

set_initial_pressure()
while True:
    f.write(f"{time.perf_counter()},{bmp.pressure},{bmp.altitude}\n")
    print(f"Time: {time.perf_counter()} Altitude: {bmp.altitude}")
    f.flush()
    time.sleep(0.01)
'''

def kijunhyoko():
    global altgnd
    for i in range(10):
        print(f"i: {i}")
        #if i > 0:
        altitude = bmp.altitude
        altgnd += altitude
        time.sleep(1)
    altgnd /= 10

"""--------------------------制御----------------------------"""
def rising_detect(): #zyouzyoukenti
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM > 10: #GtoM = koudo honnbann 10m
        print('rising_detect')
        sequence = 1
        
def falling_detect(): #rakkakenti honnbann 3m
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM < 5:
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
        running_countdown = start_timer-start_flag
        print(f'{running_countdown} seconds before running...')
    else:
        start_flag = 0
        print('standby...')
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
    mission_items.append(MissionItem(40.14259997,
                                     139.9876874,
                                     3,#altitude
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


async def landing():
    global sequence, GtoM, altitude
    print('landing...')
    await drone.action.land()
    try:
        async for in_air in drone.telemetry.in_air():
            writelog()
            if not in_air:
                print("landed")
                break
            await asyncio.sleep(1)
    except Exception as e:
        print(f"Error during landing: {e}")
        # Handle the exception (e.g., log it, retry, etc.)
    await drone.action.kill()
    await asyncio.sleep(5)

    sequence = 6

def goal():
    global sequence, start_flag
    print('goal!')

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
    

async def main():
    global sk, sequence,drone


    drone = System()
    #await init()
    
    while True:
        try:
            sk += 1
            readAccel()
            save_status(sequence)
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
                await landing()
            elif(sequence == 6):
                goal()
            else:
                error()
            #await get_gps()
            writelog()
        except KeyboardInterrupt:
            print('Program STOP....')
            pi.stop() 
            break


if __name__ == "__main__":
    print("communication device disconnected") 
    GPIO.output(16,GPIO.HIGH)
    setupicm42670()
    readAccel()
    start_time = time.perf_counter()
    define_time_now()
    setlog()
    if(sequence == 0):
        kijunhyoko()
    sequence = load_status()
    asyncio.run(main())
