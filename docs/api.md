# API 文档

## 概述

串口调试助手提供RESTful API和WebSocket接口，支持串口管理、数据传输和实时监控功能。

## 基础信息

- **基础URL**: `http://127.0.0.1:8000`
- **WebSocket URL**: `ws://127.0.0.1:8000/ws`
- **数据格式**: JSON
- **字符编码**: UTF-8

## 串口管理 API

### 获取串口列表

```http
GET /list_ports
```

**响应示例**:
```json
{
  "ports": [
    "/dev/cu.usbmodemLU_2022_88881",
    "/dev/cu.debug-console",
    "/dev/cu.Bluetooth-Incoming-Port"
  ]
}
```

### 打开串口

```http
POST /open_serial
Content-Type: application/json

{
  "port": "/dev/cu.usbmodemLU_2022_88881",
  "baudrate": 115200
}
```

**响应示例**:
```json
{
  "status": "success",
  "message": "串口已打开",
  "port": "/dev/cu.usbmodemLU_2022_88881",
  "baudrate": 115200
}
```

### 关闭串口

```http
POST /close_serial
```

**响应示例**:
```json
{
  "status": "success",
  "message": "串口已关闭"
}
```

## 数据传输 API

### 发送数据

```http
POST /send_data
Content-Type: application/json

{
  "data": "AA 55 01 02 03 E8 07 D0 C5 0D 0A"
}
```

**响应示例**:
```json
{
  "status": "success",
  "message": "数据已发送",
  "data": "AA 55 01 02 03 E8 07 D0 C5 0D 0A"
}
```

### 读取数据

```http
GET /read_data
```

**响应示例**:
```json
{
  "status": "success",
  "data": "AA 55 01 02 0F B9 0F B9 93 0D 0A",
  "timestamp": 1640995200.123
}
```

## WebSocket 接口

### 连接

```javascript
const ws = new WebSocket('ws://127.0.0.1:8000/ws');

ws.onopen = function(event) {
    console.log('WebSocket连接已建立');
};

ws.onmessage = function(event) {
    const data = event.data;
    console.log('收到数据:', data);
    // 数据格式: "AA 55 01 02 0F B9 0F B9 93 0D 0A"
};

ws.onclose = function(event) {
    console.log('WebSocket连接已关闭');
};

ws.onerror = function(error) {
    console.error('WebSocket错误:', error);
};
```

### 数据格式

WebSocket传输的数据为十六进制字符串，格式如下：

```
AA 55 01 02 0F B9 0F B9 93 0D 0A
│  │  │  │  │  │  │  │  │  │  │
│  │  │  │  │  │  │  │  │  │  └─ 帧尾 (0D 0A)
│  │  │  │  │  │  │  │  │  └──── 校验和
│  │  │  │  │  │  │  │  └─────── 数据字节4
│  │  │  │  │  │  │  └────────── 数据字节3
│  │  │  │  │  │  └───────────── 数据字节2
│  │  │  │  │  └──────────────── 数据字节1
│  │  │  │  └─────────────────── 通道数
│  │  │  └────────────────────── 命令
│  │  └───────────────────────── 帧头 (55)
│  └──────────────────────────── 帧头 (AA)
```

## 测试 API

### 发送测试数据

```http
POST /test_send
```

**响应示例**:
```json
{
  "status": "ok",
  "data": "AA 55 01 02 03 E8 07 D0 C5 0D 0A"
}
```

### 模拟串口数据

```http
POST /simulate_serial_data
```

**响应示例**:
```json
{
  "status": "success",
  "message": "模拟数据已发送",
  "count": 5
}
```

## 错误处理

### 错误响应格式

```json
{
  "status": "error",
  "message": "错误描述",
  "code": "ERROR_CODE"
}
```

### 常见错误码

- `PORT_NOT_FOUND`: 串口不存在
- `PORT_IN_USE`: 串口已被占用
- `CONNECTION_FAILED`: 连接失败
- `INVALID_DATA`: 数据格式错误
- `WEBSOCKET_ERROR`: WebSocket连接错误

## 使用示例

### Python 客户端示例

```python
import requests
import websocket
import json

# 获取串口列表
response = requests.get('http://127.0.0.1:8000/list_ports')
ports = response.json()['ports']
print(f"可用串口: {ports}")

# 打开串口
open_data = {
    "port": ports[0],
    "baudrate": 115200
}
response = requests.post('http://127.0.0.1:8000/open_serial', json=open_data)
print(response.json())

# WebSocket连接
def on_message(ws, message):
    print(f"收到数据: {message}")

def on_error(ws, error):
    print(f"错误: {error}")

def on_close(ws, close_status_code, close_msg):
    print("连接关闭")

ws = websocket.WebSocketApp("ws://127.0.0.1:8000/ws",
                          on_message=on_message,
                          on_error=on_error,
                          on_close=on_close)
ws.run_forever()
```

### JavaScript 客户端示例

```javascript
// 获取串口列表
fetch('http://127.0.0.1:8000/list_ports')
  .then(response => response.json())
  .then(data => {
    console.log('可用串口:', data.ports);
  });

// 打开串口
const openSerial = async (port, baudrate) => {
  const response = await fetch('http://127.0.0.1:8000/open_serial', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ port, baudrate })
  });
  return response.json();
};

// WebSocket连接
const ws = new WebSocket('ws://127.0.0.1:8000/ws');
ws.onmessage = (event) => {
  console.log('收到数据:', event.data);
};
```

## 注意事项

1. **串口权限**: 确保有访问串口设备的权限
2. **端口占用**: 避免同时打开同一个串口
3. **数据格式**: 发送的数据必须是有效的十六进制字符串
4. **连接管理**: 及时关闭不需要的WebSocket连接
5. **错误处理**: 实现适当的错误处理和重连机制
