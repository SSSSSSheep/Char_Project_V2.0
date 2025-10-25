import socket
import subprocess
import platform
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class NetworkDiagnoser:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port
        
    def check_system_limits(self):
        """检查系统级限制"""
        print("\n" + "="*50)
        print("系统限制检查")
        print("="*50)
        
        system = platform.system()
        print(f"操作系统: {system}")
        
        try:
            # 文件描述符限制
            if system == "Linux":
                result = subprocess.run(['ulimit', '-n'], capture_output=True, text=True, shell=True)
                print(f"文件描述符限制: {result.stdout.strip()}")
                
                # TCP 参数检查
                tcp_params = {
                    'net.ipv4.tcp_max_syn_backlog': '半连接队列大小',
                    'net.core.somaxconn': '全连接队列大小', 
                    'net.ipv4.tcp_tw_reuse': 'TIME_WAIT重用',
                    'net.ipv4.tcp_fin_timeout': 'FIN超时时间'
                }
                
                for param, desc in tcp_params.items():
                    try:
                        result = subprocess.run(['sysctl', param], capture_output=True, text=True)
                        value = result.stdout.strip().split('=')[1] if '=' in result.stdout else 'N/A'
                        print(f"{param} ({desc}): {value}")
                    except:
                        print(f"{param} ({desc}): 检查失败")
                        
        except Exception as e:
            print(f"系统限制检查失败: {e}")

    def check_port_accessibility(self):
        """检查端口可访问性"""
        print("\n" + "="*50)
        print("端口可访问性检查")
        print("="*50)
        
        # 使用多种方法检查端口
        methods = [
            self._check_by_socket_connect,
            self._check_by_socket_bind,  # 检查端口是否被占用
            self._check_by_netstat
        ]
        
        for method in methods:
            method()
    
    def _check_by_socket_connect(self):
        """通过socket连接检查"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((self.host, self.port))
            sock.close()
            
            if result == 0:
                print(f"✓ Socket连接: 端口 {self.port} 可访问")
            else:
                print(f"✗ Socket连接: 端口 {self.port} 不可访问 (错误码: {result})")
                print(f"  可能原因: 服务器未启动/防火墙拦截/网络问题")
                
        except Exception as e:
            print(f"✗ Socket连接检查失败: {e}")

    def _check_by_socket_bind(self):
        """通过socket绑定检查端口是否被占用"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            result = sock.bind((self.host, self.port))
            sock.close()
            print(f"⚠ Socket绑定: 端口 {self.port} 未被占用（服务器可能未启动）")
        except OSError as e:
            if "Address already in use" in str(e):
                print(f"✓ Socket绑定: 端口 {self.port} 已被占用（服务器可能正在运行）")
            else:
                print(f"✗ Socket绑定检查失败: {e}")

    def _check_by_netstat(self):
        """通过netstat检查端口状态"""
        try:
            if platform.system() == "Windows":
                cmd = f"netstat -an | findstr :{self.port}"
            else:
                cmd = f"netstat -tuln | grep :{self.port}"
                
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✓ Netstat: 端口 {self.port} 处于监听状态")
                print(f"  详细信息: {result.stdout.strip()}")
            else:
                print(f"✗ Netstat: 端口 {self.port} 未找到监听信息")
        except Exception as e:
            print(f"Netstat检查失败: {e}")

    def stress_test_connections(self, max_workers=10, total_connections=50):
        """压力测试连接建立能力"""
        print("\n" + "="*50)
        print(f"连接压力测试 (并发数: {max_workers}, 总连接: {total_connections})")
        print("="*50)
        
        def test_single_connection(conn_id):
            try:
                start_time = time.time()
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                sock.connect((self.host, self.port))
                connect_time = time.time() - start_time
                sock.close()
                return conn_id, True, connect_time
            except Exception as e:
                return conn_id, False, str(e)
        
        successful = 0
        failed = 0
        connection_times = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(test_single_connection, i) for i in range(total_connections)]
            
            for future in as_completed(futures):
                conn_id, success, result = future.result()
                if success:
                    successful += 1
                    connection_times.append(result)
                    print(f"✓ 连接 {conn_id}: 成功 (耗时: {result:.3f}s)")
                else:
                    failed += 1
                    print(f"✗ 连接 {conn_id}: 失败 - {result}")
        
        if connection_times:
            avg_time = sum(connection_times) / len(connection_times)
            max_time = max(connection_times)
            min_time = min(connection_times)
            print(f"\n连接统计:")
            print(f"  成功: {successful}/{total_connections} ({successful/total_connections*100:.1f}%)")
            print(f"  失败: {failed}/{total_connections}")
            print(f"  平均连接时间: {avg_time:.3f}s")
            print(f"  最慢连接: {max_time:.3f}s")
            print(f"  最快连接: {min_time:.3f}s")
        else:
            print("✗ 所有连接都失败了！")

    def run_complete_diagnosis(self):
        """运行完整诊断"""
        print("开始网络连接诊断...")
        self.check_system_limits()
        self.check_port_accessibility()
        self.stress_test_connections(max_workers=5, total_connections=20)

if __name__ == "__main__":
    diagnoser = NetworkDiagnoser()
    diagnoser.run_complete_diagnosis()