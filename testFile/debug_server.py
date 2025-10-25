# debug_server.py
import struct
import socket
import time

def debug_single_client(client_id=0):
    """调试单个客户端连接"""
    print(f"\n🔍 调试客户端 {client_id}")
    
    try:
        # 1. 连接服务器
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        print("1. 尝试连接服务器...")
        sock.connect(('127.0.0.1', 8888))
        print("   ✅ 连接成功")
        
        # 2. 发送登录消息
        nickname = f"debug_user_{client_id}"
        body = nickname.encode('utf-8')
        header = struct.pack('IIII', 1, len(body), int(time.time()), 0)
        message = header + body
        
        print(f"2. 发送登录消息: '{nickname}'")
        sock.send(message)
        print("   ✅ 登录消息发送成功")
        
        # 3. 接收并分析服务器响应
        print("3. 等待服务器响应...")
        start_time = time.time()
        
        # 接收第一个消息（应该是登录响应）
        try:
            response = sock.recv(1024)
            elapsed = time.time() - start_time
            print(f"   ✅ 收到响应: {len(response)} 字节, 耗时: {elapsed:.3f}秒")
            
            if len(response) >= 16:
                # 解析消息头
                msg_type, body_len, timestamp, user_id = struct.unpack('IIII', response[:16])
                print(f"   消息头 - 类型: {msg_type}, 长度: {body_len}, 用户ID: {user_id}")
                
                # 解析消息体
                if len(response) >= 16 + body_len:
                    body_data = response[16:16+body_len]
                    try:
                        body_text = body_data.decode('utf-8')
                        print(f"   消息体: '{body_text}'")
                        
                        # 判断是否是登录成功消息
                        if "success" in body_text.lower():
                            print("   🎉 登录成功！")
                            return True
                        else:
                            print("   ❌ 登录失败响应")
                    except:
                        print(f"   消息体(原始字节): {body_data}")
                else:
                    print("   ⚠ 消息体不完整")
            else:
                print("   ❌ 响应头不完整")
                
        except socket.timeout:
            print("   ❌ 接收超时 - 服务器没有响应")
            
        # 4. 继续接收更多消息（看看服务器在发送什么）
        print("4. 检查后续消息...")
        message_count = 0
        sock.settimeout(2)  # 设置较短超时
        
        while True:
            try:
                extra_msg = sock.recv(1024)
                if not extra_msg:
                    break
                message_count += 1
                print(f"   额外消息 {message_count}: {len(extra_msg)} 字节")
                
                if len(extra_msg) >= 16:
                    msg_type, body_len, timestamp, user_id = struct.unpack('IIII', extra_msg[:16])
                    print(f"     类型: {msg_type}, 长度: {body_len}")
                    
            except socket.timeout:
                break
                
        print(f"   总共收到 {message_count} 条额外消息")
        
        sock.close()
        return False
        
    except Exception as e:
        print(f"   ❌ 调试失败: {e}")
        return False

def check_protocol_compatibility():
    """检查协议兼容性"""
    print("\n📋 协议兼容性检查")
    
    # 测试消息打包/解包
    test_data = {'type': 1, 'length': 10, 'timestamp': 1234567890, 'user_id': 100}
    
    try:
        # 打包
        packed = struct.pack('IIII', test_data['type'], test_data['length'], 
                           test_data['timestamp'], test_data['user_id'])
        print(f"✅ 打包成功: {len(packed)} 字节")
        
        # 解包
        unpacked = struct.unpack('IIII', packed)
        print(f"✅ 解包成功: {unpacked}")
        
        # 检查字节序
        print(f"   系统字节序: {sys.byteorder}")
        
    except Exception as e:
        print(f"❌ 协议错误: {e}")

if __name__ == "__main__":
    import sys
    
    print("🚀 开始服务器调试")
    print("=" * 50)
    
    # 1. 检查协议
    check_protocol_compatibility()
    
    # 2. 测试单个客户端
    success = debug_single_client(0)
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 调试完成 - 客户端工作正常")
        print("问题可能在于并发处理，建议：")
        print("1. 减少 initial_users 到 10-20")
        print("2. 增加连接间隔时间")
    else:
        print("❌ 调试完成 - 发现协议或服务器问题")
        print("请检查：")
        print("1. 服务器是否正确处理登录消息")
        print("2. 消息类型常量是否匹配")
        print("3. 服务器是否发送了正确的登录响应")