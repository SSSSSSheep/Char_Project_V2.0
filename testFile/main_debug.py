
from protocol_validator import ProtocolValidator
from network_diagnoser import NetworkDiagnoser

def run_complete_debug():
    print("🚀 启动完整调试套件")
    
    # 1. 网络诊断
    print("\n步骤1: 网络连接诊断")
    diagnoser = NetworkDiagnoser()
    diagnoser.run_complete_diagnosis()
    
    # 2. 协议验证  
    print("\n步骤2: 协议一致性验证")
    validator = ProtocolValidator()
    validator.generate_protocol_report()
    
    print("\n🎯 调试完成！请根据上述报告定位问题。")

if __name__ == "__main__":
    run_complete_debug()