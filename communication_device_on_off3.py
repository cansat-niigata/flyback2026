import RPi.GPIO as GPIO 
import time 
import smbus
import pigpio
import adafruit_bmp3xx
import board

GPIO.setmode(GPIO.BCM)  
GPIO.setup(16,GPIO.OUT) 
channel = 1
bus = smbus.SMBus(channel)
sleep = lambda x:time.sleep(x)
sequence = 1
start_timer = 11
start_flag = 0
altgnd = 0
altitude = 0
sk = 0

#nicrom
pwm_pin = 19
duty = 1.3 #%
freq = 500
pi = pigpio.pi()
pi.hardware_PWM(pwm_pin, freq, 0)

i2c = board.I2C()
bmp = adafruit_bmp3xx.BMP3XX_I2C(i2c,0x76)
bmp.device_address = 0x76
bmp.pressure_oversampling = 8
bmp.temperature_oversampling = 2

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

def kijunhyoko():
    global altgnd
    for i in range(1000):
        print(f"i: {i}")
        if i > 49:
            altitude = bmp.altitude
            altgnd += altitude
    altgnd /= 950

"""--------------------------制御----------------------------"""
def rising_detect(): #zyouzyoukenti
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM > 3: #GtoM = koudo honnbann 3m
        print('rising_detect')
        sequence = 1
        
def falling_detect(): #rakkakenti honnbann 1m
    global sequence, GtoM, altitude
    
    altitude = bmp.altitude
    GtoM = altitude - altgnd
    if GtoM < 1:
        print('falling_detect')
        sequence = 2


def standby():
    global start_flag, start_timer, sequence, nichromestatus
    print('standby')
    readAccel()
    if start_flag >= start_timer:
        """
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
        """
        print("communication device connected")
        time.sleep(5) 
        GPIO.output(16,GPIO.LOW)
        sequence = 3
        GPIO.cleanup()
    elif acc_y < 0.4 and acc_y > -0.4 and acc_z < -0.8:
        start_flag += 1
        flying_countdown = start_timer-start_flag
        print(f'{flying_countdown} seconds before flying...')
    else:
        start_flag = 0
        print('standby...')
    sleep(0.9)

def finish():
    global sequence, start_flag
    print('finish!')

def error():
    global sequence
    print('error')

def main():
    global sk, sequence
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
                finish()
                break
            else:
                error()
        except KeyboardInterrupt:
            print('Program STOP....')
            pi.stop() 
            GPIO.cleanup()
            break

if __name__ == "__main__":
    print("communication device disconnected") 
    GPIO.output(16,GPIO.HIGH)
    setupicm42670()
    readAccel()
    start_time = time.perf_counter()
    define_time_now()
    kijunhyoko()
    main()
