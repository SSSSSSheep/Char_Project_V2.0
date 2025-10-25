# -*- coding: utf-8 -*-
# stress_test_fixed.py - 修复编码问题的压力测试

import struct
import threading
import time
import socket
import random
import sys
from datetime import datetime

# 检查Python版本并设置编码
if sys.version_info[0] < 3:
    reload(sys)
    sys.setdefaultencoding('utf-8')

class ChatClientSimulator:
    def __init__(self, host='127.0.0.1', port=8888, client_id=0):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.nickname = "user_{}".format(client_id)
        self.socket = None
        self.running = False
        self.user_id = 0
        self.connected = False
        self.messages_sent = 0
        self.messages_received = 0
        self.last_activity = 0
        self.error_occurred = False
        self.login_confirmed = False
        
        # 消息类型常量
        self.MSG_LOGIN = 1
        self.MSG_LOGOUT = 2  
        self.MSG_TEXT = 3
        self.MSG_USER_LIST = 4
        self.MSG_SYSTEM = 5
        self.MSG_ERROR = 6
        self.MSG_PRIVATE = 7
        
    def send_chat_message(self, msg_type, body):
        """发送消息到服务器 - 修复编码问题"""
        try:
            # 确保body是unicode字符串
            if sys.version_info[0] < 3:
                if isinstance(body, str):
                    body = body.decode('utf-8')
                body_bytes = body.encode('utf-8')
            else:
                body_bytes = body.encode('utf-8')
                
            body_length = len(body_bytes)
            timestamp = int(time.time())
            
            header = struct.pack('IIII', msg_type, body_length, timestamp, self.user_id)
            message = header + body_bytes
            
            self.socket.send(message)
            self.messages_sent += 1
            self.last_activity = time.time()
            return True
            
        except Exception as e:
            print("[Client {}] 发送失败: {}".format(self.client_id, e))
            self.error_occurred = True
            return False
    
    def connect(self):
        """连接服务器并发送登录请求"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5)
            self.socket.connect((self.host, self.port))
            self.socket.settimeout(2.0)
            self.running = True
            self.connected = True
            self.last_activity = time.time()
            
            # 发送登录消息
            if not self.send_chat_message(self.MSG_LOGIN, self.nickname):
                self.connected = False
                return False
                
            return True
            
        except Exception as e:
            print("[Client {}] 连接失败: {}".format(self.client_id, e))
            self.error_occurred = True
            return False
    
    def receive_messages(self):
        """接收并处理服务器消息"""
        while self.running:
            try:
                # 接收消息头
                header_data = b''
                while len(header_data) < 16 and self.running:
                    try:
                        chunk = self.socket.recv(16 - len(header_data))
                        if not chunk:
                            break
                        header_data += chunk
                    except socket.timeout:
                        continue
                
                if len(header_data) < 16:
                    if self.running:
                        print("[Client {}] 连接关闭".format(self.client_id))
                    break
                    
                # 解析消息头
                msg_type, body_length, timestamp, server_user_id = struct.unpack('IIII', header_data)
                
                # 接收消息体
                body_data = b''
                while len(body_data) < body_length and self.running:
                    try:
                        remaining = body_length - len(body_data)
                        chunk = self.socket.recv(remaining)
                        if not chunk:
                            break
                        body_data += chunk
                    except socket.timeout:
                        continue
                
                # 解码消息体 - 修复编码处理
                try:
                    if sys.version_info[0] < 3:
                        body = body_data.decode('utf-8')
                    else:
                        body = body_data.decode('utf-8', errors='ignore')
                except:
                    body = "[Binary Data]"
                
                # 处理登录成功响应
                if msg_type == self.MSG_SYSTEM and "success" in body.lower():
                    self.user_id = server_user_id
                    self.login_confirmed = True
                    print("[Client {}] 登录成功，用户ID: {}".format(self.client_id, self.user_id))
                elif msg_type == self.MSG_ERROR:
                    print("[Client {}] 服务器错误: {}".format(self.client_id, body))
                    self.error_occurred = True
                
                # 统计消息
                if len(body_data) == body_length:
                    self.messages_received += 1
                    self.last_activity = time.time()
                    
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print("[Client {}] 接收错误: {}".format(self.client_id, e))
                    self.error_occurred = True
                break
    
    def simulate_behavior(self):
        """模拟用户行为 - 使用纯英文消息避免编码问题"""
        # 等待登录确认
        wait_start = time.time()
        while not self.login_confirmed and time.time() - wait_start < 10:
            time.sleep(0.1)
            
        if not self.login_confirmed:
            print("[Client {}] 登录确认超时".format(self.client_id))
            self.error_occurred = True
            return
            
        while self.running:
            try:
                # 使用纯英文消息避免编码问题
                if random.random() < 0.10:
                    public_msgs = [
                        "Hello from {}".format(self.nickname),
                        "Test message",
                        "This is message {}".format(self.messages_sent + 1),
                        "Anyone here?",
                        "Server working well!",
                        "Good to see everyone",
                        "Testing chat system",
                        "How is everyone?",
                        "Nice to meet you all",
                        "This is a test"
                    ]
                    if self.send_chat_message(self.MSG_TEXT, random.choice(public_msgs)):
                        print("[Client {}] Sent public message".format(self.client_id))
                
                # 私聊消息也使用英文
                elif random.random() < 0.05 and self.client_id > 0:
                    target_id = random.randint(0, self.client_id - 1)
                    private_msg = "user_{}:Private message from {}".format(target_id, self.nickname)
                    if self.send_chat_message(self.MSG_PRIVATE, private_msg):
                        print("[Client {}] Sent private to user_{}".format(self.client_id, target_id))
                
                # 随机等待3-8秒
                time.sleep(random.uniform(3, 8))
                
            except Exception as e:
                print("[Client {}] Behavior error: {}".format(self.client_id, e))
                self.error_occurred = True
                break
    
    def send_message(self, message):
        """发送公聊消息"""
        return self.send_chat_message(self.MSG_TEXT, message)
    
    def send_private_message(self, target_nickname, message):
        """发送私聊消息"""
        return self.send_chat_message(self.MSG_PRIVATE, "{}:{}".format(target_nickname, message))
    
    def start(self):
        """启动客户端"""
        if self.connect():
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            behavior_thread = threading.Thread(target=self.simulate_behavior)
            behavior_thread.daemon = True
            behavior_thread.start()
            
            return True
        return False
    
    def stop(self):
        """停止客户端"""
        self.running = False
        if self.socket:
            try:
                self.send_chat_message(self.MSG_LOGOUT, "logout")
                time.sleep(0.5)
                self.socket.close()
            except:
                pass
        self.connected = False

def add_users(count, clients, threads, host, port):
    """添加指定数量的用户"""
    start_id = len(clients)
    new_clients = []
    
    print("Creating {} new clients...".format(count))
    
    success_count = 0
    for i in range(count):
        client = ChatClientSimulator(host, port, start_id + i)
        new_clients.append(client)
        clients.append(client)
        
        thread = threading.Thread(target=client.start)
        threads.append(thread)
        thread.start()
        
        if client.connected:
            success_count += 1
        
        time.sleep(0.3)
    
    # 等待登录完成
    print("Waiting for login process...")
    time.sleep(5)
    
    # 验证成功登录的客户端
    confirmed_count = 0
    for client in new_clients:
        if client.connected and client.login_confirmed and not client.error_occurred:
            confirmed_count += 1
        else:
            print("Client {} failed: connected={}, login_confirmed={}, error={}".format(
                client.client_id, client.connected, client.login_confirmed, client.error_occurred))
            client.stop()
    
    print("Successfully created {}/{} clients".format(confirmed_count, count))
    return confirmed_count

def analyze_test_results(clients):
    """分析测试结果"""
    total_clients = len(clients)
    successful_clients = sum(1 for c in clients if c.connected and c.login_confirmed and not c.error_occurred)
    total_messages_sent = sum(c.messages_sent for c in clients)
    total_messages_received = sum(c.messages_received for c in clients)
    
    print("\n" + "="*50)
    print("=== TEST REPORT ===")
    print("="*50)
    print("Total clients: {}".format(total_clients))
    print("Successful clients: {}".format(successful_clients))
    print("Success rate: {:.2%}".format(successful_clients/float(total_clients) if total_clients > 0 else 0))
    print("Total messages sent: {}".format(total_messages_sent))
    print("Total messages received: {}".format(total_messages_received))
    
    if total_messages_sent > 0:
        delivery_ratio = total_messages_received / float(total_messages_sent)
        print("Message delivery ratio: {:.2f}".format(delivery_ratio))
    
    active_clients = [c for c in clients if c.connected and c.login_confirmed and not c.error_occurred]
    if active_clients:
        avg_sent = sum(c.messages_sent for c in active_clients) / float(len(active_clients))
        avg_received = sum(c.messages_received for c in active_clients) / float(len(active_clients))
        print("Avg messages per client - Sent: {:.1f}, Received: {:.1f}".format(avg_sent, avg_received))
    
    print("\n--- Client Status Sample ---")
    for client in clients[:5]:
        status = "Active" if client.connected and client.login_confirmed else "Failed"
        print("Client {}: {}, Sent: {}, Received: {}".format(
            client.client_id, status, client.messages_sent, client.messages_received))

def test_max_concurrent_users(test_duration=300, initial_users=20, increment=10, host='127.0.0.1', port=8888):
    """主测试函数"""
    print("="*50)
    print("===== CHAT SERVER STRESS TEST =====")
    print("="*50)
    print("Server: {}:{}".format(host, port))
    print("Duration: {}s".format(test_duration))
    print("Initial users: {}".format(initial_users))
    print("Increment: {}".format(increment))
    print("Start time: {}".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    
    clients = []
    threads = []
    current_user_count = 0
    max_stable_users = 0
    start_time = time.time()
    last_increment_time = start_time
    
    try:
        # 启动初始用户
        print("\nPhase 1: Starting initial users...")
        current_user_count = add_users(initial_users, clients, threads, host, port)
        max_stable_users = current_user_count
        print("Started {} initial users".format(current_user_count))
        
        # 主测试循环
        test_round = 0
        while time.time() - start_time < test_duration:
            test_round += 1
            current_time = time.time()
            elapsed = current_time - start_time
            
            # 统计状态
            active_clients = sum(1 for c in clients if c.connected and c.login_confirmed and not c.error_occurred)
            total_errors = sum(1 for c in clients if c.error_occurred)
            error_rate = total_errors / float(len(clients)) if clients else 0
            
            print("\n[{}] Round {} - Elapsed: {:.0f}s".format(
                datetime.now().strftime('%H:%M:%S'), test_round, elapsed))
            print("Current: {} | Active: {}".format(current_user_count, active_clients))
            print("Errors: {} | Error rate: {:.2%}".format(total_errors, error_rate))
            print("Messages - Sent: {}, Received: {}".format(
                sum(c.messages_sent for c in clients), 
                sum(c.messages_received for c in clients)))
            
            # 稳定性检查
            is_stable = (error_rate < 0.05 and active_clients >= current_user_count * 0.85)
            
            if is_stable and (current_time - last_increment_time > 30):
                print("System stable, adding {} users...".format(increment))
                added = add_users(increment, clients, threads, host, port)
                if added > 0:
                    current_user_count += added
                    last_increment_time = current_time
                    max_stable_users = max(max_stable_users, current_user_count)
                    print("Increased to {} users".format(current_user_count))
                else:
                    print("Failed to add users")
                    break
            
            # 终止条件
            if error_rate >= 0.20:
                print("High error rate ({:.2%}), stopping".format(error_rate))
                break
                
            if active_clients < current_user_count * 0.5:
                print("Low active users ({}/{}), stopping".format(active_clients, current_user_count))
                break
            
            time.sleep(15)
    
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print("\nTest error: {}".format(e))
    finally:
        # 最终报告
        print("\n" + "="*50)
        print("=== TEST COMPLETED ===")
        print("="*50)
        print("Total duration: {:.1f}s".format(time.time() - start_time))
        print("Max stable users: {}".format(max_stable_users))
        print("Final users: {}".format(current_user_count))
        
        analyze_test_results(clients)
        
        print("\nCleaning up...")
        for client in clients:
            client.stop()
        
        print("Cleanup completed")

if __name__ == "__main__":
    # 使用更激进的测试参数（因为基础功能正常）
    test_max_concurrent_users(
        test_duration=300,          # 5分钟
        initial_users=30,           # 从30个开始
        increment=15,               # 每次增加15个
        host='127.0.0.1',           
        port=8888                   
    )