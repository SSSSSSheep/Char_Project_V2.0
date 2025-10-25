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
        self.user_id = 0  # 新增：存储服务器分配的用户ID（初始为0）
        
        # 消息类型常量 - 与C++服务器完全一致
        self.MSG_LOGIN = 1
        self.MSG_LOGOUT = 2
        self.MSG_TEXT = 3
        self.MSG_SYSTEM = 4
        self.MSG_USER_LIST = 5
        self.MSG_ERROR = 6
        self.MSG_PRIVATE = 7
        
    def send_chat_message(self, msg_type, body):
        """修正：按C++服务器MessageHeader格式打包（4+4+4+4=16字节）"""
        try:
            body_bytes = body.encode('utf-8')
            body_length = len(body_bytes)
            # 修正1：时间戳用秒级（C++端是uint32_t，避免毫秒级超范围）
            timestamp = int(time.time())
            # 修正2：消息头用'IIII'（4个4字节字段，匹配C++的MessageHeader）
            header = struct.pack('IIII', msg_type, body_length, timestamp, self.user_id)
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
            
            # 发送登录消息（初始user_id为0，登录后由服务器分配）
            if not self.send_chat_message(self.MSG_LOGIN, self.nickname):
                return False
            # 等待服务器返回登录结果（获取分配的user_id）
            time.sleep(1)
            return True
        except Exception as e:
            print("[Client {}] Connection failed: {}".format(self.client_id, e))
            return False
    
    def receive_messages(self):
        while self.running:
            try:
                # 接收16字节消息头（与C++格式匹配）
                header_data = self.socket.recv(16)
                if len(header_data) < 16:
                    if self.running:
                        print("[Client {}] Connection closed by server".format(self.client_id))
                    break
                    
                # 修正：按'IIII'解析消息头（匹配C++的MessageHeader）
                msg_type, body_length, timestamp, server_user_id = struct.unpack('IIII', header_data)
                
                # 登录成功后，更新本地user_id（服务器返回的分配ID）
                if msg_type == self.MSG_SYSTEM and "Login successful" in body:
                    self.user_id = server_user_id  # 关键：同步服务器分配的用户ID
                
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
                    try:
                        body = body_data.decode('utf-8')
                    except UnicodeDecodeError:
                        body = "[无法解码的消息，字节长度: {}]".format(len(body_data))
                    
                    # 打印各类消息反馈
                    if msg_type == self.MSG_PRIVATE:
                        print("[Client {} 私聊接收] {}".format(self.client_id, body))
                    elif msg_type == self.MSG_SYSTEM:
                        print("[Client {} 系统通知] {}".format(self.client_id, body))
                        # 登录成功时同步user_id
                        if "Login successful" in body:
                            self.user_id = server_user_id
                            print("[Client {}] 已分配用户ID: {}".format(self.client_id, self.user_id))
                    elif msg_type == self.MSG_ERROR:
                        print("[Client {}] 服务器错误: {}".format(self.client_id, body))
                        
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print("[Client {}] Receive error: {}".format(self.client_id, e))
                break
    
    def send_message(self, message):
        """发送公聊消息"""
        return self.send_chat_message(self.MSG_TEXT, message)
    
    def send_private_message(self, target_nickname, message):
        """发送私聊消息（格式：目标昵称:消息内容，匹配C++服务器解析逻辑）"""
        body = f"{target_nickname}:{message}"
        return self.send_chat_message(self.MSG_PRIVATE, body)
    
    def send_quit(self):
        """发送退出消息"""
        return self.send_chat_message(self.MSG_LOGOUT, self.nickname)
    
    def simulate_behavior(self, duration=60):
        """增强模拟行为，包括私聊（完善版）"""
        start_time = time.time()
        public_count = 0  # 公聊计数
        private_count = 0  # 私聊计数
        
        while time.time() - start_time < duration and self.running:
            # 15%概率发送私聊
            if random.random() < 0.15:
                if self.client_id > 0:  # 避免自己私聊自己
                    target_id = random.randint(0, self.client_id - 1)
                    target_nickname = f"user_{target_id}"
                    messages = [
                        f"Hey {target_nickname}, this is private!",
                        "Secret message just for you",
                        f"Private from user {self.client_id}"
                    ]
                    message = random.choice(messages)
                    if self.send_private_message(target_nickname, message):
                        private_count += 1
            # 20%概率发送公聊
            elif random.random() < 0.2:
                public_messages = [
                    "Hello everyone!",
                    "How is everyone doing?",
                    f"This is from {self.nickname}",
                    "Testing chat system",
                    "Anybody here?"
                ]
                public_msg = random.choice(public_messages)
                if self.send_message(public_msg):
                    public_count += 1
            
            time.sleep(random.uniform(2, 8))  # 随机间隔
        
        print(f"[Client {self.client_id}] 发送完成：公聊 {public_count} 条，私聊 {private_count} 条")
    
    def start(self, duration=60):
        if self.connect():
            # 启动接收线程
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            # 等待登录完成（确保user_id同步）
            time.sleep(2)
            
            # 模拟用户行为
            self.simulate_behavior(duration)
            
            # 发送退出命令
            print("[Client {}] 发送退出消息".format(self.client_id))
            self.send_quit()
            time.sleep(1)
            
            self.running = False
            if self.socket:
                self.socket.close()
            print("[Client {}] 已断开连接".format(self.client_id))
        else:
            print("[Client {}] 连接失败".format(self.client_id))

def run_concurrent_test(num_clients=5, test_duration=30):
    print(f"启动并发测试：{num_clients} 个客户端，持续 {test_duration} 秒...")
    
    clients = []
    threads = []
    
    for i in range(num_clients):
        client = ChatClientSimulator(client_id=i)
        clients.append(client)
        thread = threading.Thread(target=client.start, args=(test_duration,))
        thread.daemon = True
        threads.append(thread)
    
    # 分批启动客户端（避免服务器瞬间压力）
    batch_size = 3
    for i in range(0, num_clients, batch_size):
        for thread in threads[i:i+batch_size]:
            thread.start()
        print(f"已启动第 {i//batch_size + 1} 批客户端")
        time.sleep(1)
    
    # 等待测试结束
    try:
        time.sleep(test_duration + 5)
    except KeyboardInterrupt:
        print("\n测试被手动中断")
    
    active_clients = sum(1 for client in clients if client.running)
    print(f"测试结束！仍活跃的客户端：{active_clients} 个")

def run_stress_test():
    client_counts = [3, 5, 8]
    for count in client_counts:
        print(f"\n=== 压力测试：{count} 个客户端 ===")
        run_concurrent_test(num_clients=count, test_duration=20)
        time.sleep(3)

def run_single_test():
    print("=== 单客户端测试 ===")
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