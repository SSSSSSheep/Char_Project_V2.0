#ifndef CHAT_SERVER_H
#define CHAT_SERVER_H

#include "ClientManager.h"
#include "MessageHandler.h"
#include "Protocol.h"
#include <memory>
#include <atomic>
#include <thread>

class ChatServer {
public:
    ChatServer();
    ~ChatServer();
    
    bool start(int port = 8888);        //启动服务器
    void stop();                        //停止服务器
    
private:
    void initializeSocket();            //初始化套接字
    void mainLoop();                    //服务器主循环
    void handleNewConnection();         //处理新连接
    void handleClientMessage(int fd);   //处理客户端消息
    void cleanup();                     //清理资源
    
    int server_fd_;                         //服务器套接字文件描述符
    fd_set read_fds_;                       //读取文件描述符集合
    int max_fd_;                            //当前最大的文件描述符
    std::atomic<bool> is_running_{false};   //服务器运行状态
    
    std::shared_ptr<ClientManager> client_mgr_;     //客户端管理器
    std::shared_ptr<MessageHandler> msg_handler_;   //消息处理器
};

#endif