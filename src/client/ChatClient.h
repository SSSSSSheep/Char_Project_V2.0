#ifndef CHAT_CLIENT_H
#define CHAT_CLIENT_H

#include "Protocol.h"
#include <string>
#include <atomic>
#include <thread>
#include <mutex>
#include <condition_variable>

// 客户端状态
enum class ClientState {
    DISCONNECTED,   // 未连接
    CONNECTED,      // 已连接，等待登录
    LOGGING_IN,     // 登录中
    CHATTING,       // 聊天中
    DISCONNECTING   // 正在断开
};

class ChatClient {
public:
    ChatClient();
    ~ChatClient();
    
    bool connectToServer(const std::string& ip, int port = 8888);   //服务器与客户端的连接
    void disconnect();                                              //客户端退出模块
    void startUI();                                                 //客户端UI模块
    
    bool isConnected() const { return state_ != ClientState::DISCONNECTED; }    //检查连接状态
    std::string getNickname() const { return nickname_; }                       //获取昵称
    
private:
    void inputThread();                                 //处理用户输入
    void receiveThread();                               //接收服务器消息
    void displayMessage(const ChatMessage& msg);        //显示消息（扩展私聊消息显示）
    bool sendMessage(const ChatMessage& msg);           //发送消息
    void handleUserInput(const std::string& input);     //处理用户输入（新增私聊命令解析）
    void cleanup();                                     //清理资源
    
    
    int sockfd_;                            //套接字文件描述符
    std::string nickname_;                  //昵称
    ClientState state_;                     //连接与交互状态
    std::atomic<bool> should_exit_{false};  //控制客户端线程的退出
    
    std::thread input_thread_;              //处理用户输入的线程
    std::thread receive_thread_;            //负责接收消息的线程
    
    mutable std::mutex display_mutex_;      //保护UI显示操作的互斥锁
    std::condition_variable login_cv_;      //登录流程的条件变量
    std::mutex login_mutex_;                //与login_cv搭配使用的互斥锁
    bool login_success_{false};             //登录操作的结果状态
};

#endif