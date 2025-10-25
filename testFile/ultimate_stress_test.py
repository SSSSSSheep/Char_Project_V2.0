import struct
import threading
import time
import socket
import random
import sys
from datetime import datetime

class UltimateChatClient:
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
        self.error_occurred = False
        self.login_confirmed = False
        
        self.MSG_LOGIN = 1
        self.MSG_LOGOUT = 2  
        self.MSG_TEXT = 3
        self.MSG_PRIVATE = 7
    
    def send_message(self, msg_type, body):
        try:
            body_bytes = body.encode('utf-8')
            body_length = len(body_bytes)
            header = struct.pack('IIII', msg_type, body_length, int(time.time()), self.user_id)
            self.socket.send(header + body_bytes)
            self.messages_sent += 1
            return True
        except Exception as e:
            self.error_occurred = True
            return False
    
    def connect_and_login(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.host, self.port))
            self.socket.settimeout(2.0)
            self.running = True
            self.connected = True
            
            # 发送登录并等待响应
            if self.send_message(self.MSG_LOGIN, self.nickname):
                # 等待登录确认
                start_time = time.time()
                while time.time() - start_time < 8:
                    try:
                        header_data = self.socket.recv(16)
                        if len(header_data) == 16:
                            msg_type, body_length, timestamp, user_id = struct.unpack('IIII', header_data)
                            if body_length > 0:
                                body_data = self.socket.recv(body_length)
                                body = body_data.decode('utf-8', errors='ignore')
                                if "success" in body.lower():
                                    self.user_id = user_id
                                    self.login_confirmed = True
                                    return True
                    except socket.timeout:
                        continue
                    except:
                        break
            return False
        except Exception:
            return False
    
    def light_behavior(self):
        """轻量级行为模拟，减少服务器压力"""
        if not self.login_confirmed:
            return
            
        # 极简行为：只发送少量消息
        if random.random() < 0.05:  # 5%概率发送消息
            if self.send_message(self.MSG_TEXT, "Msg from {}".format(self.nickname)):
                pass
        
        # 短暂活动后进入静默
        time.sleep(random.uniform(5, 15))
    
    def start(self):
        if self.connect_and_login():
            # 简化的行为线程
            behavior_thread = threading.Thread(target=self._behavior_loop)
            behavior_thread.daemon = True
            behavior_thread.start()
            return True
        return False
    
    def _behavior_loop(self):
        while self.running and not self.error_occurred:
            self.light_behavior()
    
    def stop(self):
        self.running = False
        if self.socket:
            try:
                self.send_message(self.MSG_LOGOUT, "end")
                self.socket.close()
            except:
                pass

def ultimate_stress_test():
    """终极压力测试"""
    print("🚀 ULTIMATE STRESS TEST - 探索服务器极限")
    print("=" * 60)
    
    clients = []
    threads = []
    
    # 测试阶段
    phases = [
        {"users": 100, "duration": 60, "name": "阶段1: 100用户"},
        {"users": 150, "duration": 60, "name": "阶段2: 150用户"}, 
        {"users": 200, "duration": 60, "name": "阶段3: 200用户"},
        {"users": 250, "duration": 60, "name": "阶段4: 250用户"},
        {"users": 300, "duration": 60, "name": "阶段5: 300用户"}
    ]
    
    max_stable = 0
    start_time = time.time()
    
    try:
        for phase in phases:
            print("\n" + "="*50)
            print(phase["name"])
            print("="*50)
            
            # 创建本阶段用户
            phase_start = time.time()
            success_count = 0
            
            for i in range(phase["users"]):
                client = UltimateChatClient(client_id=len(clients))
                clients.append(client)
                
                thread = threading.Thread(target=client.start)
                threads.append(thread)
                thread.start()
                
                if client.connected:
                    success_count += 1
                
                # 快速创建，测试连接能力
                time.sleep(0.05)
            
            # 等待登录完成
            time.sleep(8)
            
            # 统计本阶段状态
            confirmed_count = sum(1 for c in clients if c.login_confirmed and not c.error_occurred)
            error_count = sum(1 for c in clients if c.error_occurred)
            
            print("连接成功: {}/{}".format(success_count, phase["users"]))
            print("登录确认: {}/{}".format(confirmed_count, phase["users"]))
            print("错误数量: {}".format(error_count))
            
            # 运行本阶段持续时间
            phase_elapsed = 0
            while phase_elapsed < phase["duration"]:
                time.sleep(10)
                phase_elapsed = time.time() - phase_start
                
                active = sum(1 for c in clients if c.login_confirmed and not c.error_occurred)
                current_errors = sum(1 for c in clients if c.error_occurred)
                error_rate = current_errors / len(clients) if clients else 0
                
                print("  [{}s] 活跃: {}/{}, 错误率: {:.2%}".format(
                    int(phase_elapsed), active, len(clients), error_rate))
                
                # 如果错误率超过10%，提前结束阶段
                if error_rate > 0.10:
                    print("错误率过高，提前结束本阶段")
                    break
            
            # 评估本阶段结果
            final_active = sum(1 for c in clients if c.login_confirmed and not c.error_occurred)
            final_error_rate = sum(1 for c in clients if c.error_occurred) / len(clients) if clients else 0
            
            if final_error_rate <= 0.05 and final_active >= phase["users"] * 0.85:
                max_stable = phase["users"]
                print("✅ {} - 通过!".format(phase["name"]))
            else:
                print("❌ {} - 未通过".format(phase["name"]))
                break
        
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    finally:
        # 最终报告
        total_time = time.time() - start_time
        total_clients = len(clients)
        successful_clients = sum(1 for c in clients if c.login_confirmed and not c.error_occurred)
        total_messages = sum(c.messages_sent for c in clients)
        
        print("\n" + "="*60)
        print("🎯 终极压力测试完成")
        print("="*60)
        print("测试时长: {:.1f}秒".format(total_time))
        print("最大稳定并发数: {}".format(max_stable))
        print("总客户端数: {}".format(total_clients))
        print("成功客户端数: {}".format(successful_clients))
        print("成功率: {:.2%}".format(successful_clients/total_clients if total_clients > 0 else 0))
        print("总消息数: {}".format(total_messages))
        
        # 清理
        print("\n清理资源...")
        for client in clients:
            client.stop()
        print("完成!")

if __name__ == "__main__":
    ultimate_stress_test()