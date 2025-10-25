#include "MessageLogger.h"
#include <chrono>
#include <iomanip>
#include <sstream>
#include <iostream>

std::string MessageLogger::getLogFileNameForType(int msg_type) {
    
    system("mkdir -p logs"); //确保日志目录存在
    auto now = std::chrono::system_clock::now();
    std::time_t now_c = std::chrono::system_clock::to_time_t(now);
    std::tm now_tm;
    localtime_r(&now_c, &now_tm); // 线程安全的本地时间转换

    std::ostringstream oss;
    oss << "logs/" << std::put_time(&now_tm, "%Y-%m-%d") << ".log";
    
    switch (msg_type)
    {
    case MSG_TEXT:
        oss <<"_public.log";     //公聊日志
        break;
    case MSG_PRIVATE:
        oss <<"_private.log";    //私聊日志
        break;
    case MSG_SYSTEM:
        oss <<"_system.log";     //系统日志
        break;
    default:
        oss <<"_other.log";      //其他日志
        break;
    }
    
    return oss.str();
}

void MessageLogger::logMessage(const ChatMessage& msg, const std::string& sender, const std::string& receiver) {
    std::lock_guard<std::mutex> lock(log_mutex_); // 确保线程安全

    std::string filename = getLogFileNameForType(msg.header.msg_type);
    std::cout<<"[DEBUG] 日志文件路径：" << filename << std::endl;
    std::ofstream log_file(filename, std::ios::app); //追加模式
    if(!log_file.is_open()) {
        std::cerr<<"Failed to open log file: " << filename << std::endl;
        return; // 无法打开日志文件，直接返回
    }

    std::cout << "[DEBUG] 开始记录日志..." << std::endl; // 新增这行
    // 格式化时间戳（转换为本地时间）
    std::time_t timestamp = msg.header.timestamp;
    std::tm local_tm;
    localtime_r(&timestamp, &local_tm); // 线程安全的本地时间转换
    std::stringstream time_ss;
    time_ss << std::put_time(&local_tm, "%H:%M:%S");

    //按消息类型记录
    log_file << "[" << time_ss.str() << "] ";
    switch(msg.header.msg_type) {
        case MSG_TEXT:
            log_file << "[公聊] " << sender <<": "<< msg.body << "\n";
            break;
        case MSG_PRIVATE:
            log_file << "[私聊] " << sender << " -> " << receiver << ": " << msg.body << "\n";
            break;
        case MSG_SYSTEM:
            log_file << "[系统] " << msg.body << "\n";
            break;
        default:
            log_file << "[其他] "  << msg.body << "\n";
            break;
    }
}