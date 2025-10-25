#include "ChatClient.h"
#include <iostream>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <cstring>
#include <cerrno>

ChatClient::ChatClient() : sockfd_(-1), state_(ClientState::DISCONNECTED) {
}

ChatClient::~ChatClient() {
    disconnect();
}

bool ChatClient::connectToServer(const std::string& ip, int port) {
    sockfd_ = socket(AF_INET, SOCK_STREAM, 0);
    if (sockfd_ < 0) {
        std::cerr << "Socket creation failed: " << strerror(errno) << std::endl;
        return false;
    }
    
    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_port = htons(port);
    
    if (inet_pton(AF_INET, ip.c_str(), &server_addr.sin_addr) <= 0) {
        std::cerr << "Invalid address: " << ip << std::endl;
        close(sockfd_);
        return false;
    }
    
    if (connect(sockfd_, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        std::cerr << "Connection failed: " << strerror(errno) << std::endl;
        close(sockfd_);
        return false;
    }
    
    state_ = ClientState::CONNECTED;
    std::cout << "Connected to server " << ip << ":" << port << std::endl;
    return true;
}

void ChatClient::disconnect() {
     // 如果已经在断开中或已断开，直接返回
    if (state_ == ClientState::DISCONNECTED || state_ == ClientState::DISCONNECTING) {
        return;
    }
    
    std::cout << "Disconnecting from server..." << std::endl;
    state_ = ClientState::DISCONNECTING;
    should_exit_ = true;
    
    // 先关闭socket，这会唤醒阻塞的recv
    if (sockfd_ >= 0) {
        // 优雅关闭：先关闭写端，等对方关闭
        shutdown(sockfd_, SHUT_WR);
        
        // 给接收线程一点时间处理
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
        
        // 然后完全关闭
        close(sockfd_);
        sockfd_ = -1;
    }
    
    // 等待线程结束（设置超时避免死锁）
    if (input_thread_.joinable()) {
        input_thread_.detach();  // 或者使用带超时的join
    }
    
    if (receive_thread_.joinable()) {
        // 设置5秒超时
        auto start = std::chrono::steady_clock::now();
        while (receive_thread_.joinable() && 
               std::chrono::steady_clock::now() - start < std::chrono::seconds(5)) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
        if (receive_thread_.joinable()) {
            receive_thread_.detach();  // 强制分离
        }
    }
    
    state_ = ClientState::DISCONNECTED;
    std::cout << "Disconnected successfully" << std::endl;
}

void ChatClient::startUI() {
    if (state_ != ClientState::CONNECTED) {
        std::cerr << "Not connected to server" << std::endl;
        return;
    }
    
    std::cout << "\n=== Chat Client ===" << std::endl;
    
    // 先启动接收线程，确保能收到服务器的消息
    receive_thread_ = std::thread(&ChatClient::receiveThread, this);
    
    // 等待接收线程启动
    std::this_thread::sleep_for(std::chrono::milliseconds(100));
    
    // 获取用户昵称
    std::cout << "Enter your nickname: ";
    std::getline(std::cin, nickname_);
    
    if (nickname_.empty()) {
        std::cout << "Nickname cannot be empty!" << std::endl;
        disconnect();
        return;
    }
    
    // 发送登录消息
    state_ = ClientState::LOGGING_IN;
    ChatMessage login_msg(MSG_LOGIN, 0, nickname_);
    if (!sendMessage(login_msg)) {
        std::cerr << "Failed to send login message" << std::endl;
        disconnect();
        return;
    }
    
    std::cout << "Logging in..." << std::endl;
    
    // 等待登录响应（带超时）
    {
        std::unique_lock<std::mutex> lock(login_mutex_);
        if (login_cv_.wait_for(lock, std::chrono::seconds(5), 
                              [this]() { return login_success_ || should_exit_; })) {
            if (!login_success_) {
                std::cout << "Login timeout or failed" << std::endl;
                disconnect();
                return;
            }
        } else {
            std::cout << "Login timeout" << std::endl;
            disconnect();
            return;
        }
    }
    
    // 登录成功，进入聊天状态
    state_ = ClientState::CHATTING;
    std::cout << "\n=== Welcome to Chat Room ===" << std::endl;
    std::cout << "Type your messages below (type '/quit' to exit)" << std::endl;
    std::cout << "=============================" << std::endl;
    
    // 在主线程中处理输入
    inputThread();
}

void ChatClient::inputThread() {
    std::string input;
    
    while (state_ == ClientState::CHATTING && !should_exit_) {
        std::cout << "> " << std::flush;
        std::getline(std::cin, input);
        
        if (input.empty()) {
            continue;
        }
        
        handleUserInput(input);
    }
    
    disconnect();
}

void ChatClient::handleUserInput(const std::string& input) {
        //处理私聊命令
    if(input.substr(0,4) == "/to "){
        if(state_ != ClientState::CHATTING){
            std::cout << "You must be in chatting state to send private messages." << std::endl;
            return;
        }

        size_t space_pos = input.find(' ', 4);
        if(space_pos == std::string::npos){ 
            std::cout<<"Usage: /to <nickname> <message>"<<std::endl;
            return;
        }

        std::string target_nick = input.substr(4, space_pos - 4);
        std::string message_content = input.substr(space_pos + 1);

        if(target_nick.empty() || message_content.empty()){
            std::cout<<"Nickname and message cannot be empty"<<std::endl;
            return;
        }

        //发送私聊消息，格式： "目标昵称:消息内容"
        ChatMessage private_msg(MSG_PRIVATE, 0, target_nick + ":" + message_content);
        if(!sendMessage(private_msg)){
            std::cerr<<"Failed to send private message."<<std::endl;   
        }
        return;
    }

    if (input == "/quit" || input == "/exit") {
        std::cout << "Quitting..." << std::endl;
        
        // 在断开前发送退出通知（如果还在聊天状态）
        if (state_ == ClientState::CHATTING && !nickname_.empty()) {
            ChatMessage logout_msg(MSG_LOGOUT, 0, nickname_);
            sendMessage(logout_msg);
            
            // 给消息一点时间发送
            std::this_thread::sleep_for(std::chrono::milliseconds(200));
        }
        
        disconnect();
        return;
    }
    
    // 只有在聊天状态下才发送消息
    if (state_ == ClientState::CHATTING) {
        ChatMessage text_msg(MSG_TEXT, 0, input);
        if (!sendMessage(text_msg)) {
            std::cerr << "Failed to send message" << std::endl;
            should_exit_ = true;
        }
    } else {
        std::cout << "Please wait, still connecting..." << std::endl;
    }
}

void ChatClient::receiveThread() {
    char buffer[4096];
    
    while (state_ != ClientState::DISCONNECTED && !should_exit_) {
        ssize_t bytes_read = recv(sockfd_, buffer, sizeof(buffer), 0);
        
        if (bytes_read <= 0) {
            if (state_ != ClientState::DISCONNECTED) {
                std::cout << "\nDisconnected from server" << std::endl;
            }
            should_exit_ = true;
            break;
        }
        
        try {
            ChatMessage msg = ChatMessage::deserialize(buffer, bytes_read);
            displayMessage(msg);
            
            // 处理登录响应
            if (state_ == ClientState::LOGGING_IN) {
                if (msg.header.msg_type == MSG_SYSTEM && 
                    msg.body.find("Login successful") != std::string::npos) {
                    std::unique_lock<std::mutex> lock(login_mutex_);
                    login_success_ = true;
                    login_cv_.notify_one();
                } else if (msg.header.msg_type == MSG_ERROR ||
                          (msg.header.msg_type == MSG_SYSTEM && 
                           msg.body.find("failed") != std::string::npos)) {     //find函数找到相应字符串
                    std::cout << "Login failed: " << msg.body << std::endl;
                    should_exit_ = true;
                    break;
                }
            }
            
        } catch (const std::exception& e) {
            std::cerr << "Error parsing message: " << e.what() << std::endl;
        }
    }
}

void ChatClient::displayMessage(const ChatMessage& msg) {
    std::lock_guard<std::mutex> lock(display_mutex_);
    
    // 清除当前的输入提示行
    std::cout << "\r";
    
    switch (msg.header.msg_type) {
        case MSG_TEXT:
            std::cout << msg.body << std::endl;
            break;
        case MSG_SYSTEM:
            std::cout << "[System] " << msg.body << std::endl;
            break;
        case MSG_USER_LIST:
            std::cout << "[User List] " << msg.body << std::endl;
            break;
        case MSG_ERROR:
            std::cout << "[Error] " << msg.body << std::endl;
            break;
        case MSG_PRIVATE:
            std::cout << "[Private] " << msg.body << std::endl;
            break;
        default:
            std::cout << "[Unknown] " << msg.body << std::endl;
            break;
    }
    
    // 重新显示输入提示（只有在聊天状态下）
    if (state_ == ClientState::CHATTING) {
        std::cout << "> " << std::flush;
    }
}

bool ChatClient::sendMessage(const ChatMessage& msg) {
    if (state_ == ClientState::DISCONNECTED || sockfd_ < 0) {
        return false;
    }
    
    auto data = msg.serialize();
    ssize_t sent = send(sockfd_, data.data(), data.size(), 0);
    return sent > 0;
}

void ChatClient::cleanup() {
    if (sockfd_ >= 0) {
        close(sockfd_);
        sockfd_ = -1;
    }
    state_ = ClientState::DISCONNECTED;
}