#!/usr/bin/env python3
"""
自定义协议示例
演示如何扩展串口调试助手以支持自定义数据协议
"""

import serial
import time
import struct
import random

class CustomProtocol:
    """自定义数据协议类"""
    
    def __init__(self):
        self.header = b'\xAA\x55'  # 帧头
        self.footer = b'\x0D\x0A'  # 帧尾
        self.command = 0x01        # 命令字节
        
    def create_packet(self, channel_count, data_values):
        """
        创建数据包
        
        Args:
            channel_count (int): 通道数量
            data_values (list): 数据值列表
            
        Returns:
            bytes: 完整的数据包
        """
        # 构建数据部分
        data_bytes = b''
        for value in data_values:
            # 将数据转换为2字节（大端序）
            data_bytes += struct.pack('>H', value)
        
        # 计算校验和
        checksum = self.calculate_checksum(data_bytes)
        
        # 组装完整数据包
        packet = (self.header + 
                 bytes([self.command]) + 
                 bytes([channel_count]) + 
                 data_bytes + 
                 bytes([checksum]) + 
                 self.footer)
        
        return packet
    
    def calculate_checksum(self, data):
        """
        计算校验和（简单异或校验）
        
        Args:
            data (bytes): 数据字节
            
        Returns:
            int: 校验和
        """
        checksum = 0
        for byte in data:
            checksum ^= byte
        return checksum
    
    def parse_packet(self, packet):
        """
        解析数据包
        
        Args:
            packet (bytes): 数据包
            
        Returns:
            dict: 解析后的数据，如果解析失败返回None
        """
        if len(packet) < 6:  # 最小包长度
            return None
            
        # 检查帧头
        if packet[:2] != self.header:
            return None
            
        # 检查帧尾
        if packet[-2:] != self.footer:
            return None
            
        # 解析数据
        command = packet[2]
        channel_count = packet[3]
        data_bytes = packet[4:-3]  # 排除帧头、命令、通道数、校验和、帧尾
        checksum = packet[-3]
        
        # 验证校验和
        if self.calculate_checksum(data_bytes) != checksum:
            return None
            
        # 解析数据值
        data_values = []
        for i in range(0, len(data_bytes), 2):
            if i + 1 < len(data_bytes):
                value = struct.unpack('>H', data_bytes[i:i+2])[0]
                data_values.append(value)
        
        return {
            'command': command,
            'channel_count': channel_count,
            'data_values': data_values,
            'checksum': checksum,
            'timestamp': time.time()
        }

def send_test_data(port, baudrate=115200, count=10):
    """
    发送测试数据到串口
    
    Args:
        port (str): 串口设备路径
        baudrate (int): 波特率
        count (int): 发送数据包数量
    """
    protocol = CustomProtocol()
    
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"串口 {port} 已打开，波特率: {baudrate}")
        
        # 发送测试数据
        for i in range(count):
            # 生成随机数据
            channel_count = 2
            data_values = [random.randint(0, 4095) for _ in range(channel_count)]
            
            # 创建数据包
            packet = protocol.create_packet(channel_count, data_values)
            
            # 发送数据
            ser.write(packet)
            print(f"发送数据包 {i+1}: {packet.hex().upper()}")
            print(f"  数据值: {data_values}")
            
            # 等待一段时间
            time.sleep(0.1)
        
        # 关闭串口
        ser.close()
        print("串口已关闭")
        
    except Exception as e:
        print(f"错误: {e}")

def receive_and_parse_data(port, baudrate=115200, duration=10):
    """
    接收并解析串口数据
    
    Args:
        port (str): 串口设备路径
        baudrate (int): 波特率
        duration (int): 接收时长（秒）
    """
    protocol = CustomProtocol()
    buffer = b''
    
    try:
        # 打开串口
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"串口 {port} 已打开，波特率: {baudrate}")
        print(f"开始接收数据，持续 {duration} 秒...")
        
        start_time = time.time()
        packet_count = 0
        
        while time.time() - start_time < duration:
            # 读取数据
            data = ser.read(1024)
            if data:
                buffer += data
                print(f"收到原始数据: {data.hex().upper()}")
                
                # 尝试解析数据包
                while len(buffer) >= 6:  # 最小包长度
                    # 查找帧头
                    header_pos = buffer.find(protocol.header)
                    if header_pos == -1:
                        buffer = b''
                        break
                    
                    # 移除帧头前的数据
                    buffer = buffer[header_pos:]
                    
                    # 查找帧尾
                    footer_pos = buffer.find(protocol.footer, 2)
                    if footer_pos == -1:
                        break
                    
                    # 提取完整数据包
                    packet = buffer[:footer_pos + 2]
                    buffer = buffer[footer_pos + 2:]
                    
                    # 解析数据包
                    parsed = protocol.parse_packet(packet)
                    if parsed:
                        packet_count += 1
                        print(f"解析数据包 {packet_count}:")
                        print(f"  命令: 0x{parsed['command']:02X}")
                        print(f"  通道数: {parsed['channel_count']}")
                        print(f"  数据值: {parsed['data_values']}")
                        print(f"  校验和: 0x{parsed['checksum']:02X}")
                        print(f"  时间戳: {parsed['timestamp']}")
                    else:
                        print(f"数据包解析失败: {packet.hex().upper()}")
        
        # 关闭串口
        ser.close()
        print(f"串口已关闭，共解析 {packet_count} 个数据包")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("用法:")
        print("  python custom_protocol.py send <串口> [波特率] [数量]")
        print("  python custom_protocol.py receive <串口> [波特率] [时长]")
        print("")
        print("示例:")
        print("  python custom_protocol.py send /dev/cu.usbmodemLU_2022_88881")
        print("  python custom_protocol.py receive /dev/cu.usbmodemLU_2022_88881 115200 10")
        sys.exit(1)
    
    mode = sys.argv[1]
    port = sys.argv[2]
    baudrate = int(sys.argv[3]) if len(sys.argv) > 3 else 115200
    
    if mode == "send":
        count = int(sys.argv[4]) if len(sys.argv) > 4 else 10
        send_test_data(port, baudrate, count)
    elif mode == "receive":
        duration = int(sys.argv[4]) if len(sys.argv) > 4 else 10
        receive_and_parse_data(port, baudrate, duration)
    else:
        print("错误: 无效的模式，请使用 'send' 或 'receive'")
        sys.exit(1)
