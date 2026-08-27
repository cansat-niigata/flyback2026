import RPi.GPIO as GPIO 
import time 

GPIO.setmode(GPIO.BCM) 
#GPIO.setup(18,GPIO.IN) 
GPIO.setup(16,GPIO.OUT) 

def standby(): 
    try:
        while True: 
            connect=int(input("connect = 1, disconnect = 0: "))
            if connect==1: 
                print("communication device connected")
                time.sleep(5) 
                GPIO.output(16,GPIO.LOW)
            elif connect==0: 
                print("communication device disconnected") 
                GPIO.output(16,GPIO.HIGH)
            time.sleep(0.001)
    except KeyboardInterrupt:
        print("KeyboardInterrupt")
    finally:
        GPIO.cleanup()

if __name__=="__main__":
    standby() 
