#!/usr/bin/env python3
"""
串口测试脚本
用于测试串口调试助手的数据接收功能
"""

import serial
import time
import random
import struct

def create_test_packet():
    """创建测试数据包"""
    # 帧头
    header = b'\xAA\x55'
    
    # 命令和通道数
    command = 0x01
    channel_count = 0x02
    
    # 生成随机ADC数据（12位，0-4095）
    data1 = random.randint(0, 4095)
    data2 = random.randint(0, 4095)
    
    # 将数据转换为字节（大端序）
    data_bytes = struct.pack('>HH', data1, data2)
    
    # 计算校验和（简单异或）
    checksum = 0
    for byte in data_bytes:
        checksum ^= byte
    
    # 帧尾
    footer = b'\x0D\x0A'
    
    # 组装完整数据包
    packet = header + bytes([command, channel_count]) + data_bytes + bytes([checksum]) + footer
    
    return packet

def send_test_data(port, baudrate=115200, count=10, interval=0.1):
    """
    发送测试数据到串口
    
    Args:
        port (str): 串口设备路径
        baudrate (int): 波特率
        count (int): 发送数据包数量
        interval (float): 发送间隔（秒）
    """
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"串口 {port} 已打开，波特率: {baudrate}")
        print(f"开始发送 {count} 个测试数据包，间隔 {interval} 秒")
        
        # 发送测试数据
        for i in range(count):
            packet = create_test_packet()
            ser.write(packet)
            
            # 解析数据包内容用于显示
            data1 = struct.unpack('>H', packet[4:6])[0]
            data2 = struct.unpack('>H', packet[6:8])[0]
            
            print(f"发送数据包 {i+1:2d}: {packet.hex().upper()}")
            print(f"  ADC1: {data1:4d} (0x{data1:03X})")
            print(f"  ADC2: {data2:4d} (0x{data2:03X})")
            print(f"  校验和: 0x{packet[8]:02X}")
            
            if i < count - 1:  # 最后一个包不需要等待
                time.sleep(interval)
        
        # 关闭串口
        ser.close()
        print("串口已关闭")
        
    except Exception as e:
        print(f"错误: {e}")

def send_continuous_data(port, baudrate=115200, duration=10, interval=0.1):
    """
    持续发送测试数据
    
    Args:
        port (str): 串口设备路径
        baudrate (int): 波特率
        duration (int): 发送时长（秒）
        interval (float): 发送间隔（秒）
    """
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"串口 {port} 已打开，波特率: {baudrate}")
        print(f"开始持续发送数据，持续 {duration} 秒，间隔 {interval} 秒")
        
        start_time = time.time()
        packet_count = 0
        
        while time.time() - start_time < duration:
            packet = create_test_packet()
            ser.write(packet)
            packet_count += 1
            
            # 每10个包显示一次信息
            if packet_count % 10 == 0:
                data1 = struct.unpack('>H', packet[4:6])[0]
                data2 = struct.unpack('>H', packet[6:8])[0]
                print(f"已发送 {packet_count} 个数据包 - ADC1: {data1}, ADC2: {data2}")
            
            time.sleep(interval)
        
        # 关闭串口
        ser.close()
        print(f"串口已关闭，共发送 {packet_count} 个数据包")
        
    except Exception as e:
        print(f"错误: {e}")

def send_specific_data(port, baudrate=115200, adc1=1000, adc2=2000):
    """
    发送指定数据
    
    Args:
        port (str): 串口设备路径
        baudrate (int): 波特率
        adc1 (int): ADC1数据值
        adc2 (int): ADC2数据值
    """
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"串口 {port} 已打开，波特率: {baudrate}")
        
        # 创建指定数据包
        header = b'\xAA\x55'
        command = 0x01
        channel_count = 0x02
        data_bytes = struct.pack('>HH', adc1, adc2)
        
        # 计算校验和
        checksum = 0
        for byte in data_bytes:
            checksum ^= byte
        
        footer = b'\x0D\x0A'
        packet = header + bytes([command, channel_count]) + data_bytes + bytes([checksum]) + footer
        
        # 发送数据
        ser.write(packet)
        print(f"发送指定数据: {packet.hex().upper()}")
        print(f"  ADC1: {adc1} (0x{adc1:03X})")
        print(f"  ADC2: {adc2} (0x{adc2:03X})")
        print(f"  校验和: 0x{checksum:02X}")
        
        # 关闭串口
        ser.close()
        print("串口已关闭")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("用法:")
        print("  python test_serial.py <模式> <串口> [参数...]")
        print("")
        print("模式:")
        print("  single <串口> [波特率] [数量] [间隔]")
        print("  continuous <串口> [波特率] [时长] [间隔]")
        print("  specific <串口> [波特率] <ADC1> <ADC2>")
        print("")
        print("示例:")
        print("  python test_serial.py single /dev/cu.usbmodemLU_2022_88881")
        print("  python test_serial.py continuous /dev/cu.usbmodemLU_2022_88881 115200 10 0.1")
        print("  python test_serial.py specific /dev/cu.usbmodemLU_2022_88881 115200 1000 2000")
        sys.exit(1)
    
    mode = sys.argv[1]
    port = sys.argv[2]
    baudrate = int(sys.argv[3]) if len(sys.argv) > 3 else 115200
    
    if mode == "single":
        count = int(sys.argv[4]) if len(sys.argv) > 4 else 10
        interval = float(sys.argv[5]) if len(sys.argv) > 5 else 0.1
        send_test_data(port, baudrate, count, interval)
        
    elif mode == "continuous":
        duration = int(sys.argv[4]) if len(sys.argv) > 4 else 10
        interval = float(sys.argv[5]) if len(sys.argv) > 5 else 0.1
        send_continuous_data(port, baudrate, duration, interval)
        
    elif mode == "specific":
        if len(sys.argv) < 5:
            print("错误: specific模式需要指定ADC1和ADC2值")
            sys.exit(1)
        adc1 = int(sys.argv[4])
        adc2 = int(sys.argv[5])
        send_specific_data(port, baudrate, adc1, adc2)
        
    else:
        print("错误: 无效的模式")
        sys.exit(1)
