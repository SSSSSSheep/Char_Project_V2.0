#include "ChatClient.h"
#include <iostream>
#include <csignal>
#include <memory>

std::unique_ptr<ChatClient> g_client;

// 信号处理函数
void signalHandler(int signal) {    
    std::cout << "\nExiting..." << std::endl;
    if (g_client) {
        g_client->disconnect();
    }
    exit(0);
}

int main() {
    // 注册信号处理
    signal(SIGINT, signalHandler);
    
    std::string server_ip;
    int port = 8888;
    
    std::cout << "=== Chat Client ===" << std::endl;
    std::cout << "Enter server IP (default: 127.0.0.1): ";
    std::getline(std::cin, server_ip);
    
    if (server_ip.empty()) {
        server_ip = "127.0.0.1";
    }
    
    g_client = std::make_unique<ChatClient>();
    
    if (!g_client->connectToServer(server_ip, port)) {
        std::cerr << "Failed to connect to server " << server_ip << ":" << port << std::endl;
        return 1;
    }
    
    g_client->startUI();
    
    std::cout << "Chat client exited." << std::endl;
    return 0;
}