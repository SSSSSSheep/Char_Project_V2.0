#ifndef MESSAGE_HANDLER_H
#define MESSAGE_HANDLER_H

#include "Protocol.h"
#include "ClientManager.h"
#include <memory>
#include <sys/socket.h> 
class MessageHandler{
public:
    MessageHandler() = default;
    ~MessageHandler() = default;

    bool handleMessage(int client_fd,const ChatMessage& msg,std::shared_ptr<ClientManager> client_mgr);             //处理消息
    void broadcastMessage(const ChatMessage& msg,std::shared_ptr<ClientManager> client_mgr,int exclude_fd = -1);    //广播消息
    void sendSystemMessage(int client_fd, const std::string& content);                                              //发送系统消息
private:
    void handleLogin(int client_fd,const ChatMessage& msg,std::shared_ptr<ClientManager> clinet_mgr);               //处理登录消息
    void handleTextMessage(int cinent_fd,const ChatMessage& msg,std::shared_ptr<ClientManager> clinet_mgr);         //处理文本消息
    void handleLogout(int client_fd,const ChatMessage& msg,std::shared_ptr<ClientManager> clinet_mgr);              //处理登出消息
    void sendUserList(int client_fd,std::shared_ptr<ClientManager>client_mgr);                                      //发送在线用户列表
    
    //新增私聊消息处理函数
    void handlePrivateMessage(int client_fd, const ChatMessage& msg, std::shared_ptr<ClientManager> client_mgr);      //处理私聊消息
};

#endif