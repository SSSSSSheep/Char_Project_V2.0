#include "ChatServer.h"
#include <iostream>
#include <sys/socket.h>
#include <netinet/in.h>
#include <unistd.h>
#include <cstring>
#include <cerrno>
#include <arpa/inet.h>

ChatServer::ChatServer() 
    : server_fd_(-1), max_fd_(0) {
    client_mgr_ = std::make_shared<ClientManager>();
    msg_handler_ = std::make_shared<MessageHandler>();
    
    FD_ZERO(&read_fds_);
}

ChatServer::~ChatServer() {
    stop();
}

bool ChatServer::start(int port) {
    initializeSocket();
    
    // 设置服务器地址
    struct sockaddr_in server_addr;
    memset(&server_addr, 0, sizeof(server_addr));
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = INADDR_ANY;
    server_addr.sin_port = htons(port);
    
    // 绑定端口
    if (bind(server_fd_, (struct sockaddr*)&server_addr, sizeof(server_addr)) < 0) {
        std::cerr << "Bind failed: " << strerror(errno) << std::endl;
        return false;
    }
    
    // 开始监听
    if (listen(server_fd_, 10) < 0) {
        std::cerr << "Listen failed: " << strerror(errno) << std::endl;
        return false;
    }
    
    // 设置文件描述符集合
    FD_SET(server_fd_, &read_fds_);
    max_fd_ = server_fd_;
    
    is_running_ = true;
    std::cout << "Chat server started on port " << port << std::endl;
    
    mainLoop();
    return true;
}

void ChatServer::initializeSocket() {
    server_fd_ = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd_ < 0) {
        throw std::runtime_error("Socket creation failed");
    }
    
    // 设置套接字选项，避免地址占用
    int opt = 1;
    if (setsockopt(server_fd_, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) < 0) {
        throw std::runtime_error("Set socket options failed");
    }
}

void ChatServer::mainLoop() {
    while (is_running_) {
        fd_set tmp_fds = read_fds_;
        
        struct timeval timeout;     // 设置1秒超时
        timeout.tv_sec = 1;         // 1秒
        timeout.tv_usec = 0;        // 0微秒
        
        int activity = select(max_fd_ + 1, &tmp_fds, nullptr, nullptr, &timeout);   // 监视文件描述符集合
        
        if (activity < 0 && errno != EINTR) {
            std::cerr << "Select error: " << strerror(errno) << std::endl;
            continue;
        }
        
        if (activity == 0) {
            continue; // 超时，继续循环
        }
        
        // 检查新连接
        if (FD_ISSET(server_fd_, &tmp_fds)) {
            handleNewConnection();
        }
        
        // 检查客户端消息
        for (int fd = 0; fd <= max_fd_; fd++) {
            if (fd != server_fd_ && FD_ISSET(fd, &tmp_fds)) {
                handleClientMessage(fd);
            }
        }
    }
}

void ChatServer::handleNewConnection() {
    struct sockaddr_in client_addr;
    socklen_t addr_len = sizeof(client_addr);
    
    int client_fd = accept(server_fd_, (struct sockaddr*)&client_addr, &addr_len);
    if (client_fd < 0) {
        std::cerr << "Accept failed: " << strerror(errno) << std::endl;
        return;
    }
    
    std::string client_ip = inet_ntoa(client_addr.sin_addr);
    
    if (client_mgr_->addClient(client_fd, client_ip)) {
        FD_SET(client_fd, &read_fds_);
        if (client_fd > max_fd_) {
            max_fd_ = client_fd;
        }
        
        std::cout << "New client connected: " << client_ip << " (fd: " << client_fd << ")" << std::endl;
        
        // 发送欢迎消息
        ChatMessage welcome_msg(MSG_SYSTEM, 0, "Welcome to chat server! Please login with your nickname.");
        auto data = welcome_msg.serialize();
        send(client_fd, data.data(), data.size(), 0);
    } else {
        close(client_fd);
    }
}

void ChatServer::handleClientMessage(int fd) {
    char buffer[4096];
    ssize_t bytes_read = recv(fd, buffer, sizeof(buffer), 0);
    
    if (bytes_read <= 0) {
        // 客户端断开连接
        auto client = client_mgr_->getClient(fd);
        if (client && client->is_logged_in) {
            std::cout << "Client disconnected: " << client->nickname << std::endl;
            
            // 广播用户离开消息
            ChatMessage leave_msg(MSG_SYSTEM, client->user_id, 
                                 "User '" + client->nickname + "' left the chat room.");
            msg_handler_->broadcastMessage(leave_msg, client_mgr_, fd);
        }
        
        close(fd);
        FD_CLR(fd, &read_fds_);
        client_mgr_->removeClient(fd);
        return;
    }
    
    try {
        ChatMessage msg = ChatMessage::deserialize(buffer, bytes_read);
        msg_handler_->handleMessage(fd, msg, client_mgr_);
    } catch (const std::exception& e) {
        std::cerr << "Message handling error: " << e.what() << std::endl;
    }
}

void ChatServer::stop() {
    if (is_running_) {
        is_running_ = false;
        cleanup();
    }
}

void ChatServer::cleanup() {
    if (server_fd_ >= 0) {
        close(server_fd_);
        server_fd_ = -1;
    }
    
    std::cout << "Chat server stopped." << std::endl;
}