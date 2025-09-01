#!/usr/bin/env python3
"""
串口测试脚本 - 模拟设备发送数据
"""
import serial
import time
import sys

def create_test_frame():
    """创建测试数据帧"""
    # 帧头: AA 55
    frame_head = [0xAA, 0x55]
    # 命令字: 0x01
    cmd = [0x01]
    # 通道数: 2
    ch_num = [0x02]
    # 数据: 通道1=1000(0x03E8), 通道2=2000(0x07D0)
    data = [0x03, 0xE8, 0x07, 0xD0]
    # 校验和: 累加和
    checksum = (cmd[0] + ch_num[0] + sum(data)) & 0xFF
    # 帧尾: 0D 0A
    frame_tail = [0x0D, 0x0A]
    
    frame = frame_head + cmd + ch_num + data + [checksum] + frame_tail
    return bytes(frame)

def main():
    if len(sys.argv) < 2:
        print("用法: python test_serial.py <串口设备>")
        print("例如: python test_serial.py /dev/cu.usbmodemLU_2022_88881")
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
        
        # 发送测试数据
        for i in range(10):
            frame = create_test_frame()
            ser.write(frame)
            print(f"发送数据帧 {i+1}: {' '.join(f'{b:02X}' for b in frame)}")
            time.sleep(1)
        
        ser.close()
        print("测试完成")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    main()
