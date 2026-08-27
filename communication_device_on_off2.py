import RPi.GPIO as GPIO 
import time 
import smbus
import pigpio

GPIO.setmode(GPIO.BCM)  
GPIO.setup(16,GPIO.OUT) 
channel = 1
bus = smbus.SMBus(channel)
sleep = lambda x:time.sleep(x)
sequence = 0
start_timer = 11
start_flag = 0
sk = 0

#nicrom
pwm_pin = 19
duty = 1.3 #%
freq = 500
pi = pigpio.pi()
pi.hardware_PWM(pwm_pin, freq, 0)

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

def standby():
    global start_flag, start_timer, sequence, nichromestatus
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
        print("standby OK")
        time.sleep(5) 
        print("communication device connected")
        time.sleep(5) 
        GPIO.output(16,GPIO.LOW)
        sequence = 1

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
    GPIO.cleanup()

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
                standby()
            elif(sequence == 1):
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
    main()
