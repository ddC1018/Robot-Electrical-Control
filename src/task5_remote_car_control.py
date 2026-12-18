from machine import Pin, PWM, UART
import time

# A电机
ain1 = Pin(20, Pin.OUT)
ain2 = Pin(21, Pin.OUT)
pwma = PWM(Pin(18))

# D电机
din1 = Pin(11, Pin.OUT)
din2 = Pin(10, Pin.OUT)
pwmd = PWM(Pin(12))

# PWM频率
pwma.freq(1000)
pwmd.freq(1000)

# 接收机iBUS串口
uart = UART(1, baudrate=115200,
            tx=Pin(4), rx=Pin(5))

# 最大速度，初始限制为50%
MAX_SPEED = 50

# 电机方向修正
A_DIR = 1
D_DIR = -1

# iBUS数据缓冲区
buffer = b""


# 电机控制
def motor(in1, in2, pwm, speed):
    speed = max(-100, min(100, speed))

    pwm.duty_u16(0)

    if speed > 0:
        in1.value(1)
        in2.value(0)

    elif speed < 0:
        in1.value(0)
        in2.value(1)

    else:
        in1.value(0)
        in2.value(0)

    pwm.duty_u16(int(abs(speed) * 65535 / 100))


# 小车停止
def stop():
    motor(ain1, ain2, pwma, 0)
    motor(din1, din2, pwmd, 0)


# iBUS协议解包
def read_ibus():
    global buffer

    channels = None

    if uart.any():
        data = uart.read()
        if data:
            buffer += data

    while len(buffer) >= 32:

        if buffer[0] != 0x20 or buffer[1] != 0x40:
            buffer = buffer[1:]
            continue

        frame = buffer[:32]

        checksum = 0xFFFF - sum(frame[:30])
        received = frame[30] | (frame[31] << 8)

        if checksum == received:
            channels = []

            for i in range(10):
                value = frame[2+i*2] | (frame[3+i*2] << 8)
                channels.append(value)

            buffer = buffer[32:]

        else:
            buffer = buffer[1:]

    return channels


# 摇杆数据转换
def joystick(value):

    if abs(value - 1500) < 40:
        return 0

    return max(-1, min(1, (value - 1500) / 500))


# 初始化
stop()

last_signal = time.ticks_ms()
last_print = time.ticks_ms()
armed = False

print("任务5：遥控小车启动")

try:
    while True:

        ch = read_ibus()

        if ch is not None:

            last_signal = time.ticks_ms()

            # 右摇杆上下控制前进后退
            forward = joystick(ch[1])

            # 右摇杆左右控制转向
            turn = joystick(ch[0])

            # 摇杆回中后才允许启动
            if not armed:
                if forward == 0 and turn == 0:
                    armed = True
                else:
                    stop()
                    continue

            # 差速控制
            speed_a = forward + turn
            speed_d = forward - turn

            # 限制最大速度
            scale = max(1, abs(speed_a), abs(speed_d))

            speed_a = int(speed_a / scale * MAX_SPEED)
            speed_d = int(speed_d / scale * MAX_SPEED)

            # 输出至两个电机
            motor(ain1, ain2, pwma, speed_a * A_DIR)
            motor(din1, din2, pwmd, speed_d * D_DIR)

            # 串口显示
            if time.ticks_diff(time.ticks_ms(), last_print) > 300:
                print("CH1:", ch[0],
                      "CH2:", ch[1],
                      "A电机:", speed_a,
                      "D电机:", speed_d)

                last_print = time.ticks_ms()

        # 无有效数据时停止
        if time.ticks_diff(time.ticks_ms(), last_signal) > 200:
            stop()
            armed = False

        time.sleep_ms(10)

finally:
    stop()