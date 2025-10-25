#ifndef MESSAGE_LOGGER_H
#define MESSAGE_LOGGER_H

#include <fstream>
#include <string>
#include <mutex>
#include "Protocol.h"

class MessageLogger {
public:
    //单列模式，确保全局唯一日志实例
    static MessageLogger& getInstance() {
        static MessageLogger instance;  // 局部静态变量，线程安全的C++11特性
        return instance;                // 返回唯一实例的引用
    }

    // 记录消息（按类型区分）
    void logMessage(const  ChatMessage& msg, const std::string& sender,const std::string& receiver = "");
private:
    MessageLogger() = default; // 私有构造函数，防止外部实例化
    ~MessageLogger() = default;
    MessageLogger& operator = (const MessageLogger&) = delete; // 禁止拷贝赋值
    MessageLogger(const MessageLogger&) = delete;              // 禁止拷贝构造

    // //获取当前日志的文件名（按日期：YYYY-MM-DD.log）
    // std::string getCurrentLogFileName();

    //获取指定类型的日志文件名后缀
    std::string getLogFileNameForType(int type);

    std::mutex log_mutex_; // 互斥锁，确保多线程环境下日志写入的线程安全
    std::string last_log_date_; // 上次日志文件的日期，避免频繁切换文件
};

#endif