from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import serial
import threading
import time
from serial.tools import list_ports
import queue
import asyncio


app = FastAPI()

# 允许跨域，便于前端本地开发
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ser = None
ser_lock = threading.Lock()
serial_config = {
    "port": None,
    "baudrate": 9600,
    "bytesize": 8,
    "parity": "N",
    "stopbits": 1
}

# WebSocket推送相关
ws_clients = set()

# 消息队列用于跨线程通信
message_queue = queue.Queue()

# 后台任务处理WebSocket消息发送
async def websocket_sender():
    """后台任务：从队列中取出消息并发送到所有WebSocket客户端"""
    while True:
        try:
            # 非阻塞方式获取消息
            message = message_queue.get_nowait()
            print(f"从队列获取消息: {message}")
            
            # 发送给所有WebSocket客户端
            if ws_clients:
                print(f"发送给 {len(ws_clients)} 个WebSocket客户端")
                disconnected_clients = set()
                
                for ws in list(ws_clients):
                    try:
                        await ws.send_text(message)
                        print(f"成功发送到WebSocket: {message}")
                    except Exception as e:
                        print(f"WebSocket发送错误: {e}")
                        disconnected_clients.add(ws)
                
                # 清理断开的客户端
                for ws in disconnected_clients:
                    ws_clients.discard(ws)
                    print(f"已移除断开的WebSocket客户端")
            
            message_queue.task_done()
            
        except queue.Empty:
            # 队列为空，等待一会儿
            await asyncio.sleep(0.01)
        except Exception as e:
            print(f"WebSocket发送任务错误: {e}")
            await asyncio.sleep(0.1)
def serial_reader_thread():
    global ser, ws_clients
    buffer = b''
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    while True:
        time.sleep(0.01)
        with ser_lock:
            if ser and ser.is_open:
                try:
                    raw = ser.read_all()
                    if raw:
                        print(f"收到原始数据: {raw.hex().upper()}")  # 调试信息
                        buffer += raw
                        print(f"当前缓冲区长度: {len(buffer)}")  # 调试信息
                        # 按包解析
                        bytes_list = [buffer[i] for i in range(len(buffer))]
                        i = 0
                        while i < len(bytes_list) - 1:
                            if bytes_list[i] == 0xAA and bytes_list[i+1] == 0x55:
                                if i+8 < len(bytes_list):
                                    for j in range(i+8, len(bytes_list)-1):
                                        if bytes_list[j] == 0x0D and bytes_list[j+1] == 0x0A:
                                            frame = bytes_list[i:j+2]
                                            checksum = frame[-3]
                                            sumval = sum(frame[2:-3]) & 0xFF
                                            if sumval == checksum:
                                                hexstr = ' '.join(f'{b:02X}' for b in frame)
                                                print(f"发送到WebSocket: {hexstr}")  # 调试信息
                                                # 将消息放入队列，由后台任务处理发送
                                                print(f"WebSocket客户端数量: {len(ws_clients)}")  # 调试信息
                                                message_queue.put(hexstr)
                                            i = j+2
                                            buffer = buffer[i:]
                                            break
                                    else:
                                        i += 1
                                else:
                                    i += 1
                            else:
                                i += 1
                except:
                    pass

# 启动串口读线程（首次打开串口时）
serial_thread_started = False
def start_serial_thread():
    global serial_thread_started
    if not serial_thread_started:
        t = threading.Thread(target=serial_reader_thread, daemon=True)
        t.start()
        serial_thread_started = True

# 新增：列出系统串口
@app.get("/list_ports")
def list_serial_ports():
    ports = list_ports.comports()
    port_list = [p.device for p in ports]
    return {"ports": port_list}

class SerialConfig(BaseModel):
    port: str
    baudrate: int
    bytesize: int
    parity: str
    stopbits: int

class SendData(BaseModel):
    data: str

@app.post("/open_serial")
def open_serial(cfg: SerialConfig):
    global ser, serial_config
    with ser_lock:
        if ser and ser.is_open:
            ser.close()
        
        # 检查串口是否被占用
        try:
            import subprocess
            result = subprocess.run(['lsof', cfg.port], capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return {"status": "error", "message": f"串口 {cfg.port} 被其他进程占用"}
        except:
            pass  # 如果lsof命令不可用，继续尝试打开串口
        
        try:
            ser = serial.Serial(
                port=cfg.port,
                baudrate=cfg.baudrate,
                bytesize=cfg.bytesize,
                parity=cfg.parity,
                stopbits=cfg.stopbits,
                timeout=0.1
            )
            serial_config = cfg.dict()
            start_serial_thread()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "msg": str(e)}
# 新增：WebSocket接口
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    ws_clients.add(ws)
    print(f"WebSocket客户端已连接，当前客户端数量: {len(ws_clients)}")  # 调试信息
    try:
        while True:
            await ws.receive_text()  # 保持连接
    except:
        pass
    finally:
        ws_clients.discard(ws)
        print(f"WebSocket客户端已断开，当前客户端数量: {len(ws_clients)}")  # 调试信息

@app.post("/close_serial")
def close_serial():
    global ser
    with ser_lock:
        if ser and ser.is_open:
            ser.close()
            return {"status": "ok"}
        return {"status": "error", "msg": "串口未打开"}

@app.post("/send_data")
def send_data(data: SendData):
    global ser
    with ser_lock:
        if ser and ser.is_open:
            ser.write(data.data.encode())
            return {"status": "ok"}
        return {"status": "error", "msg": "串口未打开"}

@app.post("/test_send")
async def test_send():
    """测试端点：直接发送测试数据到WebSocket"""
    global ws_clients
    test_data = "AA 55 01 02 03 E8 07 D0 C5 0D 0A"
    
    print(f"WebSocket客户端数量: {len(ws_clients)}")  # 调试信息
    print(f"WebSocket客户端详情: {[id(ws) for ws in ws_clients]}")  # 调试信息
    
    for ws in list(ws_clients):
        try:
            print(f"尝试发送到WebSocket客户端: {id(ws)}")  # 调试信息
            await ws.send_text(test_data)
            print(f"成功发送到WebSocket: {test_data}")  # 调试信息
        except Exception as e:
            print(f"WebSocket发送错误: {e}")  # 调试信息
    
    return {"status": "ok", "data": test_data}

@app.post("/simulate_serial_data")
async def simulate_serial_data():
    """模拟串口数据：直接发送到WebSocket"""
    global ws_clients
    import random
    
    # 创建模拟数据
    ch1_val = random.randint(0, 4095)
    ch2_val = random.randint(0, 4095)
    
    frame_head = [0xAA, 0x55]
    cmd = [0x01]
    ch_num = [0x02]
    data = [(ch1_val >> 8) & 0xFF, ch1_val & 0xFF, (ch2_val >> 8) & 0xFF, ch2_val & 0xFF]
    checksum = (cmd[0] + ch_num[0] + sum(data)) & 0xFF
    frame_tail = [0x0D, 0x0A]
    
    frame = frame_head + cmd + ch_num + data + [checksum] + frame_tail
    test_data = ' '.join(f'{b:02X}' for b in frame)
    
    print(f"模拟串口数据: {test_data} (通道1:{ch1_val}, 通道2:{ch2_val})")
    
    for ws in list(ws_clients):
        try:
            await ws.send_text(test_data)
            print(f"成功发送模拟数据到WebSocket: {test_data}")
        except Exception as e:
            print(f"WebSocket发送错误: {e}")
    
    return {"status": "ok", "data": test_data, "ch1": ch1_val, "ch2": ch2_val}

@app.get("/read_data")
def read_data():
    global ser
    with ser_lock:
        if ser and ser.is_open:
            try:
                raw = ser.read_all()
                # 解析数据包
                hexstr = raw.hex().upper()
                # 按字节分割
                bytes_list = [raw[i] for i in range(len(raw))]
                frames = []
                i = 0
                while i < len(bytes_list) - 1:
                    # 查找帧头 AA 55
                    if bytes_list[i] == 0xAA and bytes_list[i+1] == 0x55:
                        # 至少包含帧头+命令+通道+数据+校验+帧尾
                        # 最小帧长: 2(头)+1+1+2(数据)+1(校验)+2(尾)=9
                        if i+8 < len(bytes_list):
                            # 查找帧尾 0D 0A
                            # 帧尾位置未知，需遍历
                            for j in range(i+8, len(bytes_list)-1):
                                if bytes_list[j] == 0x0D and bytes_list[j+1] == 0x0A:
                                    frame = bytes_list[i:j+2]
                                    # 校验累加和
                                    checksum = frame[-3]
                                    sumval = sum(frame[2:-3]) & 0xFF
                                    if sumval == checksum:
                                        # 有效帧，转16进制字符串
                                        frames.append(' '.join(f'{b:02X}' for b in frame))
                                    i = j+2
                                    break
                            else:
                                i += 1
                        else:
                            i += 1
                    else:
                        i += 1
                # 返回所有有效帧
                return {"status": "ok", "data": '\n'.join(frames)}
            except Exception as e:
                return {"status": "error", "msg": str(e)}
        return {"status": "error", "msg": "串口未打开"}

@app.on_event("startup")
async def startup_event():
    """应用启动时启动后台任务"""
    asyncio.create_task(websocket_sender())
    print("WebSocket发送后台任务已启动")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
