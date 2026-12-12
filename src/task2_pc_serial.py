# 任务二：Pico 2W 与电脑串口通信测试

print("==============================")
print("任务二：串口通信测试")
print("设备：Raspberry Pi Pico 2W")
print("通信方式：USB CDC")
print("==============================")

print("等待电脑发送指令...")
print("支持指令：PING、STATUS、EXIT")

while True:

    # 接收电脑发送的指令
    指令 = input("PC> ").strip()

    print("[Pico] 收到指令：", 指令)

    if 指令.upper() == "PING":
        print("[Pico] 回复：PONG")

    elif 指令.upper() == "STATUS":
        print("[Pico] 状态：正常")

    elif 指令.upper() == "EXIT":
        print("[Pico] 通信测试结束")
        break

    else:
        print("[Pico] 未知指令")