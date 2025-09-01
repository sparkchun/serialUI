#!/usr/bin/env python3
"""
单次发送测试脚本 - 发送数据后立即关闭串口
"""
import serial
import time
import sys
import random

def create_test_frame():
    """创建测试数据帧"""
    # 帧头: AA 55
    frame_head = [0xAA, 0x55]
    # 命令字: 0x01
    cmd = [0x01]
    # 通道数: 2
    ch_num = [0x02]
    # 数据: 通道1=随机值, 通道2=随机值
    ch1_val = random.randint(0, 4095)  # 12位ADC值
    ch2_val = random.randint(0, 4095)
    data = [(ch1_val >> 8) & 0xFF, ch1_val & 0xFF, (ch2_val >> 8) & 0xFF, ch2_val & 0xFF]
    # 校验和: 累加和
    checksum = (cmd[0] + ch_num[0] + sum(data)) & 0xFF
    # 帧尾: 0D 0A
    frame_tail = [0x0D, 0x0A]
    
    frame = frame_head + cmd + ch_num + data + [checksum] + frame_tail
    return bytes(frame), ch1_val, ch2_val

def main():
    if len(sys.argv) < 2:
        print("用法: python send_once_test.py <串口设备>")
        print("例如: python send_once_test.py /dev/cu.usbmodemLU_2022_88881")
        return
    
    port = sys.argv[1]
    
    try:
        # 打开串口
        ser = serial.Serial(
            port=port,
            baudrate=115200,
            bytesize=8,
            parity='N',
            stopbits=1,
            timeout=1
        )
        print(f"已连接到串口: {port}")
        
        # 发送一个测试数据帧
        frame, ch1_val, ch2_val = create_test_frame()
        ser.write(frame)
        print(f"发送数据帧: {' '.join(f'{b:02X}' for b in frame)} (通道1:{ch1_val}, 通道2:{ch2_val})")
        
        # 立即关闭串口
        ser.close()
        print("串口已关闭，Web界面现在可以接收数据")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    main()
