# 串口调试助手 (Serial Debug Assistant)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

基于Web架构的实时串口数据调试工具，提供数据可视化、协议解析和实时监控功能。适用于硬件开发、嵌入式系统调试和物联网设备开发。

## ✨ 特性

- 🔌 **多串口支持** - 自动检测串口设备
- 📊 **实时数据可视化** - 基于ECharts的实时数据图表显示
- 🔄 **WebSocket通信** - 低延迟的实时数据传输
- 📦 **协议解析** - 自定义数据包格式解析和验证
- 🧪 **测试工具** - 内置数据模拟和测试功能
- 🎯 **跨平台兼容** - 支持Windows、macOS、Linux操作系统
- 🚀 **模块化设计** - 便于功能扩展和二次开发

## 🎯 适用场景

- 嵌入式设备调试
- 传感器数据监控
- 物联网设备开发
- 串口通信测试
- 实时数据可视化
- 硬件原型验证

## 🏗️ 技术架构

### 后端技术栈
- **FastAPI** - 现代Python Web框架
- **uvicorn** - 高性能ASGI服务器
- **pyserial** - 跨平台串口通信库
- **asyncio** - 异步编程支持
- **queue** - 线程安全的消息队列

### 前端技术栈
- **HTML5/CSS3/JavaScript** - 现代Web标准
- **ECharts** - 数据可视化库
- **WebSocket** - 实时双向通信协议

### 数据协议格式
```
┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐
│  帧头   |  命令    │ 通道数    │  数据   │ 校验和   │  帧尾    │
│  AA 55  │   01    │   02    │ 4字节   │  1字节  │ 0D 0A   │
└─────────┴─────────┴─────────┴────────┴─────────┴─────────┘
```

## 📁 项目结构

```
serialUI/
├── backend/                    # 后端服务
│   ├── main.py                # 主程序入口
│   ├── requirements.txt       # Python依赖
│   └── venv/                 # 虚拟环境
├── frontend/                  # 前端界面
│   └── index.html            # 主页面
├── docs/                     # 文档目录
│   └── api.md               # API文档
├── examples/                 # 示例代码
│   ├── test_serial.py       # 串口测试脚本
│   └── custom_protocol.py   # 自定义协议示例
├── LICENSE                   # 开源协议
└── README.md                # 项目说明
```

## 🚀 快速开始

### 环境要求

- Python 3.9+
- 现代浏览器 (Chrome, Firefox, Safari, Edge)
- 串口设备 (可选，用于实际硬件测试)

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/your-username/serialUI.git
cd serialUI
```

2. **安装后端依赖**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **启动服务**
```bash
# 启动后端服务
python main.py

# 新开终端，启动前端服务
cd frontend
python3 -m http.server 3000
```

4. **访问应用**
- 打开浏览器访问: http://127.0.0.1:3000
- 选择串口设备并设置波特率
- 点击"打开串口"开始调试

## 🔧 开发指南

### 核心架构设计

项目采用**生产者-消费者模式**解决跨线程通信问题：

```python
# 核心架构：消息队列 + 后台任务
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  串口线程   │───▶│  消息队列   │───▶│  WebSocket  │
│ (生产者)    │    │ (缓冲区)    │    │ (消费者)    │
└─────────────┘    └─────────────┘    └─────────────┘
```

### 关键代码解析

#### 1. 消息队列机制
```python
import queue
import asyncio

# 全局消息队列
message_queue = queue.Queue()

# 串口线程：数据生产者
def serial_reader_thread():
    while True:
        data = serial_port.read()
        if is_valid_packet(data):
            hexstr = format_packet(data)
            message_queue.put(hexstr)  # 放入队列

# 后台任务：数据消费者
async def websocket_sender():
    while True:
        try:
            message = message_queue.get_nowait()
            await broadcast_to_clients(message)
        except queue.Empty:
            await asyncio.sleep(0.01)
```

#### 2. WebSocket连接管理
```python
# 客户端连接池
ws_clients = set()

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    ws_clients.add(ws)
    try:
        while True:
            await ws.receive_text()  # 保持连接
    except:
        pass
    finally:
        ws_clients.discard(ws)  # 清理连接
```

### 扩展开发

#### 自定义数据协议
```python
# 在 main.py 中修改协议解析函数
def parse_custom_protocol(data):
    """自定义协议解析"""
    if len(data) >= 8:
        header = data[:2]
        command = data[2]
        length = data[3]
        payload = data[4:4+length]
        checksum = data[4+length]
        footer = data[5+length:]
        
        if validate_checksum(payload, checksum):
            return {
                'header': header.hex(),
                'command': command,
                'payload': payload.hex(),
                'timestamp': time.time()
            }
    return None
```

#### 添加新的API端点
```python
@app.post("/custom_command")
async def send_custom_command(command: str):
    """发送自定义命令到串口"""
    if serial_port and serial_port.is_open:
        serial_port.write(command.encode())
        return {"status": "success", "command": command}
    return {"status": "error", "message": "串口未打开"}
```

#### 自定义数据可视化
```javascript
// 在 index.html 中添加新的图表类型
function createCustomChart(data) {
    const option = {
        title: { text: '自定义数据图表' },
        xAxis: { type: 'time' },
        yAxis: { type: 'value' },
        series: [{
            data: data,
            type: 'line',
            smooth: true
        }]
    };
    customChart.setOption(option);
}
```

## 🛠️ 常见问题解决

### 1. 服务启动失败
```bash
# 问题：端口被占用
ERROR: [Errno 48] address already in use

# 解决：检查并清理端口
lsof -i :8000
kill PID
```

### 2. WebSocket连接失败
```bash
# 问题：跨域访问错误
net::ERR_CONNECTION_REFUSED

# 解决：使用HTTP服务器
cd frontend
python3 -m http.server 3000
```

### 3. 串口权限问题
```bash
# 问题：串口访问被拒绝
Permission denied: /dev/ttyUSB0

# 解决：添加用户到dialout组
sudo usermod -a -G dialout $USER
# 重新登录生效
```

### 4. 数据不显示
- 检查WebSocket连接状态
- 查看后端日志输出
- 验证数据包格式
- 确认串口波特率设置

## 📚 API文档

### 串口管理
- `GET /list_ports` - 获取可用串口列表
- `POST /open_serial` - 打开串口连接
- `POST /close_serial` - 关闭串口连接

### 数据传输
- `WebSocket /ws` - 实时数据流
- `POST /send_data` - 发送数据到串口
- `GET /read_data` - 读取串口数据

### 测试功能
- `POST /test_send` - 发送测试数据
- `POST /simulate_serial_data` - 模拟串口数据

## 🎨 界面预览

```
┌─────────────────────────────────────────┐
│ 串口调试助手 v1.0                        │
├─────────────────────────────────────────┤
│ 串口选择: [COM3 ▼] 波特率: [115200 ▼]   │
│ [打开串口] [关闭串口] [测试WebSocket]    │
├─────────────────────────────────────────┤
│ 实时数据流                              │
│ ┌─────────────────────────────────────┐ │
│ │ AA 55 01 02 0F B9 0F B9 93 0D 0A   │ │
│ │ AA 55 01 02 0F B8 0F B9 92 0D 0A   │ │
│ │ ...                                │ │
│ └─────────────────────────────────────┘ │
├─────────────────────────────────────────┤
│ ADC数据曲线                             │
│ ┌─────────────────────────────────────┐ │
│ │     📈 实时图表显示区域              │ │
│ │                                     │ │
│ └─────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   硬件设备      │    │   后端服务      │    │   前端页面      │
│                 │    │                 │    │                 │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │ 串口数据  │──┼────┼──│ 串口线程  │  │    │  │ WebSocket │  │
│  └───────────┘  │    │  └───────────┘  │    │  └───────────┘  │
│                 │    │        │        │    │        │        │
│                 │    │        ▼        │    │        │        │
│                 │    │  ┌───────────┐  │    │        │        │
│                 │    │  │ 消息队列  │  │    │        │        │
│                 │    │  └───────────┘  │    │        │        │
│                 │    │        │        │    │        │        │
│                 │    │        ▼        │    │        │        │
│                 │    │  ┌───────────┐  │    │        │        │
│                 │    │  │ 后台任务  │──┼────┼────────┘        │
│                 │    │  └───────────┘  │    │                 │
│                 │    │                 │    │  ┌───────────┐  │
│                 │    │                 │    │  │ 数据解析  │  │
│                 │    │                 │    │  └───────────┘  │
│                 │    │                 │    │        │        │
│                 │    │                 │    │        ▼        │
│                 │    │                 │    │  ┌───────────┐  │
│                 │    │                 │    │  │ ADC曲线   │  │
│                 │    │                 │    │  └───────────┘  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🧪 测试功能

### 内置测试工具
- **WebSocket连接测试** - 验证实时通信
- **数据模拟功能** - 生成测试数据包
- **协议解析测试** - 验证数据格式
- **串口连接测试** - 检查硬件连接

### 使用测试功能
1. 点击"测试WebSocket"验证连接
2. 点击"模拟串口数据"生成测试数据
3. 观察数据解析和图表更新
4. 连接真实硬件进行实际测试

## 🚀 性能特点

- **低延迟**: 毫秒级数据传输
- **高并发**: 支持多客户端连接
- **稳定性**: 队列机制确保数据不丢失
- **可扩展**: 模块化设计便于功能扩展
- **跨平台**: 支持主流操作系统

## 🤝 贡献指南

### 如何贡献
1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 开发规范
- 遵循 PEP 8 Python 代码规范
- 添加适当的注释和文档
- 编写单元测试
- 更新相关文档

## 📄 开源协议

本项目采用 MIT 协议 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代Python Web框架
- [ECharts](https://echarts.apache.org/) - 数据可视化库
- [pyserial](https://pyserial.readthedocs.io/) - 串口通信库
- 所有贡献者和用户的支持

## 📞 联系方式

- 项目主页: https://github.com/your-username/serialUI
- 问题反馈: https://github.com/your-username/serialUI/issues
- 邮箱: your-email@example.com

---

⭐ 如果这个项目对您有帮助，请给个 Star 支持一下！
