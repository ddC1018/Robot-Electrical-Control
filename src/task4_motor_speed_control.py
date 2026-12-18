from machine import Pin, PWM
import time

# ===== 电机引脚配置 =====

AIN1 = Pin(20, Pin.OUT)
AIN2 = Pin(21, Pin.OUT)

PWMA = PWM(Pin(18))
PWMA.freq(1000)

# ===== 初始化 =====

AIN1.value(0)
AIN2.value(0)
PWMA.duty_u16(0)


# ===== 电机控制函数 =====

def motor_forward(speed):
    PWMA.duty_u16(0)
    AIN1.value(1)
    AIN2.value(0)
    PWMA.duty_u16(int(speed * 65535 / 100))


def motor_backward(speed):
    PWMA.duty_u16(0)
    AIN1.value(0)
    AIN2.value(1)
    PWMA.duty_u16(int(speed * 65535 / 100))


def motor_stop():
    PWMA.duty_u16(0)
    AIN1.value(0)
    AIN2.value(0)


# ===== 主测试程序 =====

print("MG310 Motor Test Start")

motor_stop()
time.sleep(1)

print("Forward 25%")
motor_forward(25)
time.sleep(2)

print("Stop")
motor_stop()
time.sleep(1)

print("Backward 25%")
motor_backward(25)
time.sleep(2)

print("Stop")
motor_stop()

print("Test Finished")