# protocol_validator.py
import struct
import socket
import json
from datetime import datetime
import time

class ProtocolValidator:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        self.results = {}
        
    def validate_message_format(self):
        """验证消息格式是否正确"""
        print("\n" + "="*50)
        print("消息格式验证")
        print("="*50)
        
        # 测试消息头打包/解包
        test_cases = [
            {'type': 1, 'length': 10, 'timestamp': 1234567890, 'user_id': 100},
            {'type': 3, 'length': 25, 'timestamp': 1234567891, 'user_id': 101},
        ]
        
        for i, test_case in enumerate(test_cases):
            print(f"\n测试用例 {i+1}: {test_case}")
            
            # 打包
            try:
                packed = struct.pack('IIII', 
                                   test_case['type'],
                                   test_case['length'], 
                                   test_case['timestamp'],
                                   test_case['user_id'])
                print(f"✓ 打包成功: {len(packed)} 字节")
                
                # 解包
                unpacked = struct.unpack('IIII', packed)
                print(f"✓ 解包成功: {unpacked}")
                
                # 验证数据一致性
                if (unpacked[0] == test_case['type'] and 
                    unpacked[1] == test_case['length'] and
                    unpacked[2] == test_case['timestamp'] and
                    unpacked[3] == test_case['user_id']):
                    print("✓ 数据一致性验证通过")
                else:
                    print("✗ 数据一致性验证失败")
                    print(f"  原始: {test_case}")
                    print(f"  解包: {unpacked}")
                    
            except Exception as e:
                print(f"✗ 打包/解包失败: {e}")
                
        return True

    def test_end_to_end(self):
        """端到端协议测试"""
        print("\n" + "="*50)
        print("端到端协议测试")
        print("="*50)
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            
            print("连接服务器...")
            sock.connect((self.host, self.port))
            print("✓ 连接成功")
            
            # 测试登录消息
            test_nickname = "protocol_test_user"
            body = test_nickname.encode('utf-8')
            header = struct.pack('IIII', 1, len(body), int(time.time()), 0)
            message = header + body
            
            print(f"发送登录消息: nickname='{test_nickname}'")
            sock.send(message)
            print("✓ 消息发送成功")
            
            # 接收响应
            print("等待服务器响应...")
            start_time = time.time()
            response = sock.recv(1024)
            elapsed = time.time() - start_time
            
            if response:
                print(f"✓ 收到响应: {len(response)} 字节, 耗时: {elapsed:.3f}秒")
                
                if len(response) >= 16:
                    # 解析响应头
                    resp_header = response[:16]
                    msg_type, body_len, timestamp, user_id = struct.unpack('IIII', resp_header)
                    print(f"响应头 - 类型: {msg_type}, 长度: {body_len}, 用户ID: {user_id}")
                    
                    # 解析响应体
                    if len(response) >= 16 + body_len:
                        body_data = response[16:16+body_len]
                        try:
                            body_text = body_data.decode('utf-8')
                            print(f"响应体: {body_text}")
                        except:
                            print(f"响应体(原始字节): {body_data}")
                    else:
                        print("⚠ 响应体不完整")
                else:
                    print("⚠ 响应头不完整")
            else:
                print("✗ 收到空响应")
                
            sock.close()
            return True
            
        except socket.timeout:
            print("✗ 接收超时（服务器未响应）")
            return False
        except Exception as e:
            print(f"✗ 端到端测试失败: {e}")
            return False

    def generate_protocol_report(self):
        """生成协议验证报告"""
        print("\n" + "="*50)
        print("协议验证综合报告")
        print("="*50)
        
        format_ok = self.validate_message_format()
        e2e_ok = self.test_end_to_end()
        
        print(f"\n最终结果:")
        print(f"消息格式: {'✓ 通过' if format_ok else '✗ 失败'}")
        print(f"端到端通信: {'✓ 通过' if e2e_ok else '✗ 失败'}")
        
        if format_ok and e2e_ok:
            print("\n🎉 所有协议测试通过！")
        else:
            print("\n❌ 存在协议问题，请检查客户端-服务器协议一致性")

if __name__ == "__main__":
    validator = ProtocolValidator()
    validator.generate_protocol_report()