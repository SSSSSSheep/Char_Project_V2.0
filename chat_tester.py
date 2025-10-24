# -*- coding: utf-8 -*-  # 解决中文编码问题
import struct
import threading
import time
import socket
import random
import sys

class ChatClientSimulator:
    def __init__(self, host='127.0.0.1', port=8888, client_id=0):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.nickname = "user_{}".format(client_id)
        self.socket = None
        self.running = False
        
        # 消息类型常量 - 需与C++服务器完全一致
        self.MSG_LOGIN = 1
        self.MSG_LOGOUT = 2
        self.MSG_TEXT = 3
        self.MSG_SYSTEM = 4
        self.MSG_USER_LIST = 5
        self.MSG_ERROR = 6
        
    def send_chat_message(self, msg_type, body):
        """按照C++服务器的消息协议发送消息（核心修复点）"""
        try:
            # 1. 修复：消息头格式与C++服务器对齐（假设服务器消息头为16字节）
            # C++服务器消息头结构推测：
            # struct MessageHeader {
            #     int msg_type;       // 4字节
            #     int body_length;    // 4字节
            #     long long timestamp;// 8字节（之前漏了这个字段！）
            # };
            body_bytes = body.encode('utf-8')  # 先转字节流，确保长度计算正确
            body_length = len(body_bytes)      # 修复：用字节数计算长度（而非字符串长度）
            timestamp = int(time.time() * 1000)  # 生成毫秒级时间戳（与服务器类型一致）
            
            # 2. 修复：按C++结构体打包16字节头（'IIq'对应4+4+8字节）
            header = struct.pack('IIq', msg_type, body_length, timestamp)  # 关键修复！
            
            # 组合消息（头+体）
            message = header + body_bytes
            self.socket.send(message)
            print("[Client {} SEND] Type: {}, Length: {}, Body: {}".format(
                self.client_id, msg_type, body_length, body))
            return True
        except Exception as e:
            print("[Client {}] Send failed: {}".format(self.client_id, e))
            return False
    
    def connect(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5)
            self.socket.connect((self.host, self.port))
            self.running = True
            print("[Client {}] Connected as {}".format(self.client_id, self.nickname))
            
            # 发送登录消息（使用修复后的消息格式）
            if not self.send_chat_message(self.MSG_LOGIN, self.nickname):
                return False
            return True
        except Exception as e:
            print("[Client {}] Connection failed: {}".format(self.client_id, e))
            return False
    
    def receive_messages(self):
        while self.running:
            try:
                # 1. 修复：接收16字节消息头（与C++服务器对应）
                header_data = self.socket.recv(16)
                if len(header_data) < 16:
                    if self.running:
                        print("[Client {}] Connection closed by server".format(self.client_id))
                    break
                    
                # 2. 修复：按C++消息头结构解析（16字节拆分为4+4+8）
                msg_type, body_length, timestamp = struct.unpack('IIq', header_data)
                
                # 接收消息体
                body_data = b''
                while len(body_data) < body_length:
                    try:
                        chunk = self.socket.recv(body_length - len(body_data))
                        if not chunk:
                            break
                        body_data += chunk
                    except socket.timeout:
                        continue
                
                if len(body_data) == body_length:
                    # 3. 修复：容错解码（避免服务器返回非UTF-8数据导致崩溃）
                    try:
                        body = body_data.decode('utf-8')
                    except UnicodeDecodeError:
                        body = "[无法解码的消息，字节长度: {}]".format(len(body_data))
                    
                    # 打印关键消息（如登录结果）
                    if msg_type == self.MSG_SYSTEM and "Login successful" in body:
                        print("[Client {}] Login successful".format(self.client_id))
                    elif msg_type == self.MSG_ERROR:
                        print("[Client {}] 服务器错误: {}".format(self.client_id, body))
                        
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print("[Client {}] Receive error: {}".format(self.client_id, e))
                break
    
    def send_message(self, message):
        """发送文本消息"""
        return self.send_chat_message(self.MSG_TEXT, message)
    
    def send_quit(self):
        """发送退出消息"""
        return self.send_chat_message(self.MSG_LOGOUT, self.nickname)
    
    def simulate_behavior(self, duration=60):
        """模拟用户行为"""
        start_time = time.time()
        message_count = 0
        
        while time.time() - start_time < duration and self.running:
            if random.random() < 0.2:  # 20%概率发送消息
                messages = [
                    "Hello everyone!",
                    "How is everyone doing?",
                    "This is message from {}".format(self.nickname),
                    "Testing chat system",
                    "Anybody here?",
                    "I'm user {}".format(self.client_id),
                    "Good to see you all!",
                    "How's the weather?",
                    "Testing message {}".format(message_count),
                    "Hello from client {}".format(self.client_id)
                ]
                message = random.choice(messages)
                if self.send_message(message):
                    message_count += 1
                else:
                    break
            
            time.sleep(random.uniform(2, 8))  # 随机等待
        
        print("[Client {}] Sent {} messages".format(self.client_id, message_count))
    
    def start(self, duration=60):
        if self.connect():
            # 启动接收线程
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            # 等待登录完成
            time.sleep(2)
            
            # 模拟用户行为
            self.simulate_behavior(duration)
            
            # 发送退出命令
            print("[Client {}] Sending quit message".format(self.client_id))
            self.send_quit()
            time.sleep(1)
            
            self.running = False
            if self.socket:
                self.socket.close()
            print("[Client {}] Disconnected".format(self.client_id))
        else:
            print("[Client {}] Failed to connect".format(self.client_id))

def run_concurrent_test(num_clients=5, test_duration=30):
    print("Starting concurrent test with {} clients for {} seconds...".format(num_clients, test_duration))
    
    clients = []
    threads = []
    
    for i in range(num_clients):
        client = ChatClientSimulator(client_id=i)
        clients.append(client)
        thread = threading.Thread(target=client.start, args=(test_duration,))
        thread.daemon = True
        threads.append(thread)
    
    # 分批启动，避免瞬间压力
    batch_size = 3
    for i in range(0, num_clients, batch_size):
        batch_threads = threads[i:i+batch_size]
        for thread in batch_threads:
            thread.start()
        print("Started batch {}".format(i//batch_size + 1))
        time.sleep(1)
    
    # 等待测试结束
    print("All clients started. Waiting for test to complete...")
    try:
        time.sleep(test_duration + 5)
    except KeyboardInterrupt:
        print("\n测试被手动中断")
    
    # 检查活跃客户端
    active_clients = sum(1 for client in clients if client.running)
    print("Test completed! {} clients still active".format(active_clients))

def run_stress_test():
    client_counts = [3, 5, 8]
    for count in client_counts:
        print("\n=== Stress Test with {} clients ===".format(count))
        run_concurrent_test(num_clients=count, test_duration=20)
        time.sleep(3)

def run_single_test():
    print("=== Single Client Test ===")
    client = ChatClientSimulator(client_id=0)
    client.start(duration=15)

if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 单用户测试")
    print("2. 固定用户数测试 (5用户)")
    print("3. 压力测试 (逐步增加用户)")
    
    choice = input("请输入选择 (1, 2 或 3): ").strip()

    if choice == "1":
        run_single_test()
    elif choice == "2":
        run_concurrent_test(num_clients=5, test_duration=30)
    elif choice == "3":
        run_stress_test()
    else:
        print("无效选择，运行单用户测试")
        run_single_test()