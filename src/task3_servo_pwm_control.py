# 任务三：Pico 2W 控制 RDS3218 舵机角度
# MicroPython | PWM: GP15 | 50 Hz
#
# 接线：
#   Pico GP15  -> 舵机信号线（黄/橙）
#   UBEC +5V   -> 舵机红线
#   UBEC GND   -> 舵机棕/黑线
#   Pico GND   -> UBEC GND（共地）
#
# Pico 通过 USB 连接电脑供电；舵机由独立 UBEC 供电。
# 不要把 UBEC +5V 接到 Pico 的 GPIO 或 3V3 引脚。

from machine import Pin, PWM
import time

SERVO_PIN = 15
PWM_FREQ = 50                 # 舵机常用控制频率：50 Hz
PERIOD_US = 20_000            # 50 Hz 对应 20,000 us

# 保守的初始脉宽范围，硬件验证后再按舵机实际行程校准
MIN_PULSE_US = 1200
MAX_PULSE_US = 1800

servo = PWM(Pin(SERVO_PIN))
servo.freq(PWM_FREQ)


def set_pulse_us(pulse_us):
    """直接设置舵机脉宽（微秒）。"""
    pulse_us = max(MIN_PULSE_US, min(MAX_PULSE_US, int(pulse_us)))
    duty = int(pulse_us * 65535 / PERIOD_US)
    servo.duty_u16(duty)
    return pulse_us


def set_angle(command_angle):
    """
    将软件指令角度 0~180 映射到 1200~1800 us。
    注意：这是指令映射值，实际机械角度需根据舵机安装和行程校准。
    """
    command_angle = max(0, min(180, int(command_angle)))
    pulse_us = MIN_PULSE_US + (
        (MAX_PULSE_US - MIN_PULSE_US) * command_angle // 180
    )
    actual_pulse = set_pulse_us(pulse_us)
    print("指令角度:", command_angle, "脉宽:", actual_pulse, "us")


def demo():
    """小幅度往返演示，便于硬件联调。"""
    for angle in (90, 60, 90, 120, 90):
        set_angle(angle)
        time.sleep(1.5)


print("===================================")
print("任务三：Pico 2W 舵机角度控制")
print("PWM 引脚：GP15 | 频率：50 Hz")
print("输入 0~180 控制指令角度；输入 d 运行演示；输入 q 退出")
print("===================================")

# 上电先给中位指令
set_angle(90)

while True:
    try:
        command = input("请输入角度 / d / q：").strip().lower()

        if command == "q":
            print("退出，关闭 PWM 输出")
            servo.duty_u16(0)
            servo.deinit()
            break

        elif command == "d":
            demo()

        else:
            angle = int(command)
            if not 0 <= angle <= 180:
                print("请输入 0 到 180 之间的整数。")
            else:
                set_angle(angle)

    except ValueError:
        print("输入无效：请输入 0~180 的整数、d 或 q。")
    except KeyboardInterrupt:
        print("程序中断，关闭 PWM 输出")
        servo.duty_u16(0)
        servo.deinit()
        break
