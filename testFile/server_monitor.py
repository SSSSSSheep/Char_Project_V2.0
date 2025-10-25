import time
import threading
from collections import deque

class ServerCommunicationMonitor:
    def __init__(self):
        self.message_log = deque(maxlen=1000)  # 保留最近1000条消息记录
        self.connection_stats = {
            'total_connections': 0,
            'successful_logins': 0,
            'failed_logins': 0,
            'total_messages_sent': 0,
            'total_messages_received': 0
        }
        self.start_time = time.time()
        
    def log_connection_attempt(self, client_id, success, reason=""):
        """记录连接尝试"""
        timestamp = time.time()
        event = {
            'timestamp': timestamp,
            'client_id': client_id,
            'type': 'connection',
            'success': success,
            'reason': reason
        }
        self.message_log.append(event)
        
        self.connection_stats['total_connections'] += 1
        if success:
            self.connection_stats['successful_logins'] += 1
        else:
            self.connection_stats['failed_logins'] += 1
            
        status = "成功" if success else f"失败({reason})"
        print(f"[{time.strftime('%H:%M:%S')}] 连接 {client_id}: {status}")

    def log_message(self, client_id, direction, msg_type, body_length, success=True):
        """记录消息通信"""
        timestamp = time.time()
        event = {
            'timestamp': timestamp,
            'client_id': client_id,
            'type': 'message',
            'direction': direction,  # 'send' or 'receive'
            'msg_type': msg_type,
            'body_length': body_length,
            'success': success
        }
        self.message_log.append(event)
        
        if direction == 'send':
            self.connection_stats['total_messages_sent'] += 1
        else:
            self.connection_stats['total_messages_received'] += 1

    def generate_report(self):
        """生成监控报告"""
        current_time = time.time()
        uptime = current_time - self.start_time
        
        print("\n" + "="*60)
        print("服务器通信监控报告")
        print("="*60)
        
        print(f"运行时间: {uptime:.1f} 秒")
        print(f"\n连接统计:")
        stats = self.connection_stats
        print(f"  总连接尝试: {stats['total_connections']}")
        print(f"  成功登录: {stats['successful_logins']}")
        print(f"  失败登录: {stats['failed_logins']}")
        
        if stats['total_connections'] > 0:
            success_rate = stats['successful_logins'] / stats['total_connections'] * 100
            print(f"  登录成功率: {success_rate:.1f}%")
        
        print(f"\n消息统计:")
        print(f"  总发送消息: {stats['total_messages_sent']}")
        print(f"  总接收消息: {stats['total_messages_received']}")
        
        # 最近事件
        print(f"\n最近事件 (最新10条):")
        recent_events = list(self.message_log)[-10:]
        for event in recent_events:
            time_str = time.strftime('%H:%M:%S', time.localtime(event['timestamp']))
            if event['type'] == 'connection':
                status = "成功" if event['success'] else f"失败({event['reason']})"
                print(f"  [{time_str}] 连接 {event['client_id']}: {status}")
            else:
                direction = "发送" if event['direction'] == 'send' else "接收"
                status = "成功" if event['success'] else "失败"
                print(f"  [{time_str}] 消息 {event['client_id']}: {direction} 类型{event['msg_type']} {status}")

# 使用示例
def create_monitored_client(client_id, host, port, monitor):
    """创建带有监控的客户端"""
    # 这里可以包装你的ChatClientSimulator
    # 在关键节点调用monitor的日志方法
    pass