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


sleep = lambda x:time.sleep(x)

timedata = datetime.datetime.now()
filename = 'log_box_3/sample_'+timedata.strftime('%Y%m%d_%H%M%S') + '.csv'
file = open(filename, 'a', encoding='UTF-8')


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
    file.write("altitude"+",")
    file.flush()
    file.write("acc_x"+",")
    file.write("acc_y"+",")
    file.write("acc_z"+",")
    file.flush()
    file.write("latitude"+",")
    file.write("longitude"+",")
    file.write("\r")
    file.flush()


def writelog():
    file.write(str(time.perf_counter()-start_time)+",")
    file.write(str(altitude)+",")
    file.flush()
    file.write(str(acc_x)+",")
    file.write(str(acc_y)+",")
    file.write(str(acc_z)+",")
    file.flush()
    file.write(str(latitude)+",")
    file.write(str(longitude)+",")
    file.flush()
    file.write("\r")
    file.flush()

    print(f"time: {time.perf_counter()-start_time}, altitude: {altitude}, acc_x: {acc_x}, acc_y: {acc_y}, acc_z: {acc_z}, latitude: {latitude}, longitude: {longitude}")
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



"""--------------------------制御----------------------------"""

async def get_gps():
    global drone, latitude, longitude
    async for position in drone.telemetry.position():
        latitude = position.latitude_deg
        longitude = position.longitude_deg
        #print(f"latitude: {latitude} longitude: {longitude}")
        break
    

async def main():
    global altitude, acc_x, acc_y, acc_z, latitude, longitude

    await init()
    while True:
        try:
            altitude = bmp.altitude
            readAccel()
            #await get_gps()
            writelog()
        except KeyboardInterrupt:
            print('Program STOP....')
            break


if __name__ == "__main__":
    setupicm42670()
    readAccel()
    start_time = time.perf_counter()
    define_time_now()
    setlog()
    asyncio.run(main())
