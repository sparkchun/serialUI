# 贡献指南

感谢您对串口调试助手项目的关注！我们欢迎各种形式的贡献，包括但不限于：

- 🐛 报告Bug
- 💡 提出新功能建议
- 📝 改进文档
- 🔧 提交代码修复
- 🎨 优化用户界面

## 开发环境设置

### 1. 克隆项目

```bash
git clone https://github.com/your-username/serialUI.git
cd serialUI
```

### 2. 设置后端环境

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 启动开发服务器

```bash
# 后端服务
python main.py

# 前端服务（新终端）
cd frontend
python3 -m http.server 3000
```

## 代码规范

### Python 代码规范

- 遵循 [PEP 8](https://pep8.org/) 代码风格
- 使用 4 个空格缩进
- 行长度不超过 88 字符
- 使用有意义的变量和函数名

```python
# 好的示例
def parse_serial_data(raw_data):
    """解析串口数据包"""
    if len(raw_data) < 6:
        return None
    
    header = raw_data[:2]
    if header != b'\xAA\x55':
        return None
    
    # ... 更多代码

# 不好的示例
def p(data):
    if len(data)<6:return None
    if data[:2]!=b'\xAA\x55':return None
```

### JavaScript 代码规范

- 使用 2 个空格缩进
- 使用 `const` 和 `let` 而不是 `var`
- 使用箭头函数和现代ES6+语法
- 添加适当的注释

```javascript
// 好的示例
const parseWebSocketData = (data) => {
    try {
        const hexString = data.trim();
        const bytes = hexString.split(' ').map(hex => parseInt(hex, 16));
        return validatePacket(bytes);
    } catch (error) {
        console.error('数据解析错误:', error);
        return null;
    }
};

// 不好的示例
function p(d){
    var h=d.trim().split(' ');
    for(var i=0;i<h.length;i++)h[i]=parseInt(h[i],16);
    return v(h);
}
```

## 提交规范

### 提交信息格式

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<类型>[可选范围]: <描述>

[可选正文]

[可选脚注]
```

**类型**:
- `feat`: 新功能
- `fix`: 修复Bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

**示例**:
```
feat(serial): 添加自定义协议支持
fix(websocket): 修复跨线程通信问题
docs(api): 更新API文档
style(frontend): 优化界面布局
```

### 分支命名

- `feature/功能名称` - 新功能开发
- `fix/问题描述` - Bug修复
- `docs/文档更新` - 文档相关
- `refactor/重构内容` - 代码重构

## 测试指南

### 运行测试

```bash
# 后端测试
cd backend
python -m pytest tests/

# 前端测试（如果有）
cd frontend
npm test
```

### 测试覆盖

- 单元测试：测试单个函数和类
- 集成测试：测试API端点
- 端到端测试：测试完整用户流程

### 测试示例

```python
# tests/test_serial_parser.py
import pytest
from main import parse_serial_data

def test_valid_packet():
    """测试有效数据包解析"""
    data = b'\xAA\x55\x01\x02\x03\xE8\x07\xD0\xC5\x0D\x0A'
    result = parse_serial_data(data)
    assert result is not None
    assert result['command'] == 0x01
    assert result['channel_count'] == 0x02

def test_invalid_packet():
    """测试无效数据包"""
    data = b'\x00\x00\x01\x02\x03'
    result = parse_serial_data(data)
    assert result is None
```

## 文档贡献

### 文档类型

- **README.md**: 项目概述和快速开始
- **docs/api.md**: API文档
- **docs/tutorial.md**: 教程和示例
- **代码注释**: 函数和类的文档字符串

### 文档规范

- 使用清晰的标题结构
- 提供代码示例
- 包含必要的截图或图表
- 保持文档的时效性

## 问题报告

### Bug报告模板

```markdown
**Bug描述**
简要描述Bug

**重现步骤**
1. 打开...
2. 点击...
3. 看到错误

**预期行为**
描述期望的行为

**实际行为**
描述实际发生的情况

**环境信息**
- 操作系统: 
- Python版本: 
- 浏览器: 
- 串口设备: 

**截图**
如果适用，请添加截图

**日志信息**
相关的错误日志或控制台输出
```

### 功能请求模板

```markdown
**功能描述**
简要描述想要的功能

**使用场景**
描述为什么需要这个功能

**解决方案**
如果有想法，描述可能的解决方案

**替代方案**
描述考虑过的其他解决方案
```

## 代码审查

### 审查清单

- [ ] 代码符合项目规范
- [ ] 添加了适当的测试
- [ ] 更新了相关文档
- [ ] 没有引入新的警告或错误
- [ ] 性能影响评估
- [ ] 安全性考虑

### 审查流程

1. 创建Pull Request
2. 等待代码审查
3. 根据反馈修改代码
4. 通过所有测试
5. 合并到主分支

## 发布流程

### 版本号规范

使用 [语义化版本](https://semver.org/) 规范：

- `MAJOR`: 不兼容的API修改
- `MINOR`: 向下兼容的功能性新增
- `PATCH`: 向下兼容的问题修正

### 发布步骤

1. 更新版本号
2. 更新CHANGELOG.md
3. 创建Git标签
4. 发布到GitHub Releases
5. 更新文档

## 社区准则

### 行为准则

- 尊重所有贡献者
- 使用友好和包容的语言
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 沟通渠道

- **GitHub Issues**: Bug报告和功能请求
- **GitHub Discussions**: 一般讨论和问题
- **Pull Requests**: 代码贡献和审查

## 许可证

通过贡献代码，您同意您的贡献将在MIT许可证下发布。

## 感谢

感谢所有为这个项目做出贡献的开发者！您的努力让这个项目变得更好。

---

如果您有任何问题，请随时在GitHub上创建Issue或联系维护者。
