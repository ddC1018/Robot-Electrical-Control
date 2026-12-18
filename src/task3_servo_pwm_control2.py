from machine import PWM
from machine import Pin
from time import sleep
servo = PWM(Pin(10))
servo.freq(50)
def set_angle(angle):
    pulse = 500 + angle/180*2000
    duty = int(pulse/20000*65536)
    servo.duty_u16(duty)
while True:
    set_angle(20)
    sleep(1)
    set_angle(170)
    sleep(1)
    
