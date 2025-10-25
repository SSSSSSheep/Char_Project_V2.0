好的！我来为你编写一个专业且真实的README文档：

# C++ 多用户实时聊天系统

一个基于C++开发的高性能多用户实时聊天系统，采用客户端-服务器架构，支持多用户实时文字通信。

## 📊 项目概览

- **架构模式**: Reactor模型 + Select I/O多路复用
- **并发性能**: 稳定支持300+并发用户
- **协议类型**: 自定义二进制协议
- **测试验证**: 1000连接压力测试，40.9%成功率

## 🏗️ 系统架构

### 核心组件
```
ChatServer/
├── Server/           # 服务器核心逻辑
│   ├── Protocol.h    # 协议定义
│   ├── ChatServer.h  # 服务器主类
│   └── ChatServer.cpp
├── Client/           # 客户端实现
├── Tests/            # 压力测试脚本
└── Build/            # 构建文件
```

### 协议设计
```cpp
// 消息头 (16字节)
struct MessageHeader {
    uint32_t msg_type;    // 消息类型
    uint32_t msg_length;  // 消息体长度  
    uint32_t timestamp;   // 时间戳
    uint32_t user_id;     // 用户ID
};

// 支持的消息类型
enum MessageType {
    MSG_LOGIN = 1,    // 登录
    MSG_LOGOUT,       // 登出
    MSG_TEXT,         // 文本消息
    MSG_USER_LIST,    // 用户列表
    MSG_SYSTEM,       // 系统消息
    MSG_ERROR,        // 错误消息
    MSG_PRIVATE       // 私聊消息
};
```

## 🚀 功能特性

### 已实现功能
- ✅ 用户登录/登出管理
- ✅ 实时公聊消息广播
- ✅ 点对点私聊消息
- ✅ 在线用户列表维护
- ✅ 系统通知消息
- ✅ 连接心跳检测
- ✅ 线程安全资源管理

### 技术特性
- **高性能网络**: Select多路复用，单线程处理所有连接
- **可靠协议**: 自定义二进制协议，解决TCP粘包问题
- **资源安全**: RAII机制管理资源，无内存泄漏
- **并发安全**: 互斥锁保护共享资源

## 📈 性能表现

### 压力测试结果
| 指标 | 结果 |
|------|------|
| 稳定并发用户 | 300+ |
| 最大连接尝试 | 1000 |
| 连接成功率 | 40.9% |
| 消息吞吐量 | 921条/测试周期 |
| 系统稳定性 | 零内存泄漏 |

### 测试环境
```bash
# 压力测试命令
python stress_test.py --users 1000 --duration 300

# 监控指标
- 连接成功率
- 消息收发比例  
- 系统资源占用
- 错误率统计
```

## 🛠️ 构建与运行

### 环境要求
- Linux 系统
- GCC 4.8+ 或 Clang 3.5+
- CMake 3.10+

### 编译运行
```bash
# 克隆项目
git clone https://github.com/SSSSSSheep/Char_Project_V2.0.git
cd chat-server

# 编译项目
mkdir build && cd build
cmake ..
make

# 启动服务器
./ChatServer

# 启动客户端 (新终端)
./ChatClient

```

### 快速测试
```bash
# 单客户端测试
python testFile/debug_server.py

# 性能基准测试  
python testFile/stress_test.py --users 100 --duration 60
```

## 🔧 使用说明

### 服务器命令
```bash
./ChatServer [选项]
选项:
  -p, --port <port>      服务器端口 (默认: 8888)
  -h, --host <host>      绑定地址 (默认: 0.0.0.0)
  -v, --verbose          详细日志输出
```

### 客户端功能
- 自动连接服务器
- 发送公聊消息
- 私聊命令: `/to <用户名> <消息>`
- 退出命令: `/quit`

## 🧪 测试验证

### 测试覆盖
- [x] 单元测试 - 协议序列化/反序列化
- [x] 集成测试 - 客户端服务器完整流程
- [x] 压力测试 - 高并发场景验证
- [x] 稳定性测试 - 长时间运行检测

### 测试脚本
```python

# 并发压力测试  
python testFile/stress_test.py --users 300 --duration 180

# 协议验证测试
python testFile/protocol_test.py
```

## 📚 学习收获

通过本项目，深入掌握：

### 核心技术
- Linux 系统编程与网络编程
- I/O 多路复用模型 (Select)
- 多线程并发与线程安全
- 自定义网络协议设计
- 高性能服务器架构

### 工程实践
- CMake 项目构建管理
- Git 版本控制流程
- 压力测试与性能分析
- 内存泄漏检测与调试

## 🚀 后续规划

### 短期优化
- [ ] 连接池优化资源管理
- [ ] 日志系统完善
- [ ] 配置化参数调整

### 长期演进  
- [ ] 迁移到 Epoll 事件驱动
- [ ] 支持万级并发连接
- [ ] 集群化分布式部署
- [ ] 数据库持久化存储

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目代码仅供学习交流使用。

## 👥 作者

**杨俊伟**
- GitHub: [@SSSSSSheep](https://github.com/SSSSSSheep)
- 博客: [CSDN技术博客](https://blog.csdn.net/m0_75144071)

---

**⭐ 如果这个项目对你有帮助，请给它一个星标！** 
