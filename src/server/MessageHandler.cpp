#include "MessageHandler.h"
#include <iostream>
#include <sstream>
#include <sys/socket.h>  // 添加 send 函数声明
#include <unistd.h>      // 添加 close 函数声明
#include "MessageLogger.h"  // 替换为你实际的日志类头文件路径
#include "Protocol.h"       // 确保包含了 ChatMessage 结构体的定义

bool MessageHandler::handleMessage(int client_fd, const ChatMessage& msg, 
                                  std::shared_ptr<ClientManager> client_mgr) {
    auto client = client_mgr->getClient(client_fd);
    
    // 状态验证：未登录用户只能发送登录消息
    if (!client || !client->is_logged_in) {
        if (msg.header.msg_type != MSG_LOGIN) {
            sendSystemMessage(client_fd, "Please login first");
            return false;
        }
    }
    
    // 状态验证：已登录用户不能再次登录
    if (client && client->is_logged_in && msg.header.msg_type == MSG_LOGIN) {
        sendSystemMessage(client_fd, "Already logged in");
        return false;
    }
    
    switch (msg.header.msg_type) {
        case MSG_LOGIN:
            handleLogin(client_fd, msg, client_mgr);
            break;
        case MSG_TEXT:
            handleTextMessage(client_fd, msg, client_mgr);  // 修正拼写
            break;
        case MSG_LOGOUT:
            handleLogout(client_fd, msg, client_mgr);
            break;
        case MSG_PRIVATE:
            handlePrivateMessage(client_fd, msg, client_mgr);  // 处理私聊消息(新增)
            break;
        default:
            std::cout << "Unknown message type: " << msg.header.msg_type << std::endl;
            sendSystemMessage(client_fd, "Unknown message type");
            return false;
    }
    return true;
}

void MessageHandler::handleLogin(int client_fd, const ChatMessage& msg, 
                                std::shared_ptr<ClientManager> client_mgr) {
    uint32_t user_id = 0;
    if (client_mgr->loginClient(client_fd, msg.body, user_id)) {
        // 登录成功
        ChatMessage response(MSG_SYSTEM, user_id, "Login successful! Welcome to chat room.");
        auto data = response.serialize();
        ::send(client_fd, data.data(), data.size(), 0);  // 使用 ::send 避免歧义
        
        // 广播用户加入消息
        ChatMessage broadcast_msg(MSG_SYSTEM, user_id, 
                                 "User '" + msg.body + "' joined the chat room.");
        broadcastMessage(broadcast_msg, client_mgr, client_fd);
        
        // 发送在线用户列表给新用户
        sendUserList(client_fd, client_mgr);
        
        // 更新其他用户的在线列表
        auto online_users = client_mgr->getOnlineUsers();
        for (const auto& user : online_users) {
            if (user.fd != client_fd) {
                sendUserList(user.fd, client_mgr);
            }
        }
        
        std::cout << "User '" << msg.body << "' logged in with ID: " << user_id << std::endl;
    } else {
        // 登录失败
        sendSystemMessage(client_fd, "Login failed: nickname already in use.");
    }

    // 记录登录消息日志
    ChatMessage broadcast_msg(MSG_SYSTEM, user_id, 
                             "User '" + msg.body + "' logged in.");
    MessageLogger::getInstance().logMessage(broadcast_msg, "system");
}

void MessageHandler::handleTextMessage(int client_fd, const ChatMessage& msg,  // 修正拼写
                                      std::shared_ptr<ClientManager> client_mgr) {
    auto client = client_mgr->getClient(client_fd);
    if (!client || !client->is_logged_in) {
        sendSystemMessage(client_fd, "Please login before sending messages");
        return;
    }
    
    // 格式化消息: [昵称] 消息内容
    std::string formatted_msg = "[" + client->nickname + "] " + msg.body;
    ChatMessage broadcast_msg(MSG_TEXT, client->user_id, formatted_msg);
    
    broadcastMessage(broadcast_msg, client_mgr, client_fd);
    std::cout << "Message from " << client->nickname << ": " << msg.body << std::endl;
    MessageLogger::getInstance().logMessage(broadcast_msg, client->nickname);
    
}

void MessageHandler::handleLogout(int client_fd, const ChatMessage& msg, 
                                 std::shared_ptr<ClientManager> client_mgr) {
    (void)msg;  // 明确表示不使用这个参数，保持接口统一性
    
    auto client = client_mgr->getClient(client_fd);
    if (client && client->is_logged_in) {
        std::cout << "User '" << client->nickname << "' logged out" << std::endl;
        
        // 广播用户离开消息
        ChatMessage broadcast_msg(MSG_SYSTEM, client->user_id, 
                                 "User '" + client->nickname + "' left the chat room.");
        broadcastMessage(broadcast_msg, client_mgr, client_fd);
        
        // 从客户端管理器中移除
        client_mgr->removeClient(client_fd);
        
        // 更新其他用户的在线列表
        auto online_users = client_mgr->getOnlineUsers();
        for (const auto& user : online_users) {
            sendUserList(user.fd, client_mgr);
        }
    }

    // 记录登出消息日志
    ChatMessage broadcast_msg(MSG_SYSTEM, client ? client->user_id : 0, 
                                 "User '" + (client ? client->nickname : "unknown") + "' logged out.");
    MessageLogger::getInstance().logMessage(broadcast_msg,"system");
}

void MessageHandler::broadcastMessage(const ChatMessage& msg, 
                                     std::shared_ptr<ClientManager> client_mgr, 
                                     int exclude_fd) {
    auto online_users = client_mgr->getOnlineUsers();
    auto serialized_msg = msg.serialize();
    
    for (const auto& client : online_users) {
        if (client.fd != exclude_fd) {
            ssize_t sent = ::send(client.fd, serialized_msg.data(), serialized_msg.size(), 0);  // 使用 ::send
            if (sent <= 0) {
                std::cout << "Failed to send message to client: " << client.nickname << std::endl;
            }
        }
    }
}

void MessageHandler::sendUserList(int client_fd, std::shared_ptr<ClientManager> client_mgr) {
    auto online_users = client_mgr->getOnlineUsers();
    std::stringstream user_list;
    user_list << "Online users (" << online_users.size() << "): ";
    
    for (size_t i = 0; i < online_users.size(); ++i) {
        user_list << online_users[i].nickname;
        if (i < online_users.size() - 1) {
            user_list << ", ";
        }
    }
    
    ChatMessage user_list_msg(MSG_USER_LIST, 0, user_list.str());
    auto data = user_list_msg.serialize();
    ::send(client_fd, data.data(), data.size(), 0);  // 使用 ::send
}

void MessageHandler::sendSystemMessage(int client_fd, const std::string& content) {
    ChatMessage msg(MSG_SYSTEM, 0, content);
    auto data = msg.serialize();
    ::send(client_fd, data.data(), data.size(), 0);  // 使用 ::send
}

void MessageHandler::handlePrivateMessage(int client_fd, const ChatMessage& msg, 
                                        std::shared_ptr<ClientManager> client_mgr) {
   auto sender = client_mgr->getClient(client_fd);
   if(!sender || !sender->is_logged_in) {
       sendSystemMessage(client_fd, "Please login before sending private messages");
       return;
   }

   // 解析私聊消息内容，格式: "目标昵称:消息内容"
   size_t colon_pos = msg.body.find(':');
   if(colon_pos == std::string::npos) {
       sendSystemMessage(client_fd, "Invalid private message format. Use 'nickname:message'");
       return;
   }
   std::string target_nickname = msg.body.substr(0, colon_pos);
   std::string private_content = msg.body.substr(colon_pos + 1);

   if(target_nickname.empty() || private_content.empty()) {
       sendSystemMessage(client_fd, "Nickname and message cannot be empty");
       return;
   }

   //查找目标用户
   auto online_users = client_mgr->getOnlineUsers();
   int target_fd = -1;
   for(const auto& user : online_users){
       if(user.nickname == target_nickname){
           target_fd = user.fd;
           break;
       }
   }

   if(target_fd == -1){
       sendSystemMessage(client_fd, "User '" + target_nickname + "' not found or offline.");
       return;
   }

   //格式化私聊消息并发送给用户目标
  std::string formatted_msg = "[" + target_nickname + "] " + private_content;
  ChatMessage private_msg(MSG_PRIVATE, sender->user_id, formatted_msg); 
  auto data = private_msg.serialize();
  ::send(target_fd, data.data(), data.size(), 0);  // 使用 ::send

   // 向发送者确认消息已发送
    sendSystemMessage(client_fd, "Private message sent to '" + target_nickname + "'.");

    // 记录私聊消息日志
    MessageLogger::getInstance().logMessage(private_msg, sender->nickname, target_nickname);
} 