#include "ChatServer.h"
#include <iostream>
#include <csignal>
#include <memory>

std::unique_ptr<ChatServer> g_server;

// 处理终止信号，优雅关闭服务器
void signalHandler(int signal) {
    (void)signal;
    std::cout << "\nReceived signal, shutting down..." << std::endl;
    if (g_server) {
        g_server->stop();
    }
}

int main() {
    signal(SIGINT, signalHandler);  //  Ctrl+C中断
    signal(SIGTERM, signalHandler); //  终止信号
    
    try {
        g_server = std::make_unique<ChatServer>();
        
        std::cout << "Starting Chat Server..." << std::endl;
        std::cout << "Press Ctrl+C to stop the server." << std::endl;
        
        if (g_server->start(8888)) {
            std::cout << "Server exited normally." << std::endl;
        } else {
            std::cerr << "Failed to start server." << std::endl;
            return 1;
        }
    } catch (const std::exception& e) {
        std::cerr << "Server error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}