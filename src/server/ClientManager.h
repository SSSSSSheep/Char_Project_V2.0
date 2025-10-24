#ifndef CLIENT_MANAGER_H
#define CLIENT_MANAGER_H

#include <unordered_map>
#include <mutex>
#include <string>
#include <vector>
#include <atomic>
#include <ctime>

struct ClientInfo {
    int fd;                     // 套接字描述符
    std::string nickname;       // 昵称
    std::string ip;             // IP地址
    uint32_t user_id;           // 用户ID
    time_t connect_time;        // 连接时间
    bool is_logged_in;          // 是否已登录
    
    ClientInfo(int sock_fd, const std::string& client_ip) 
        : fd(sock_fd), ip(client_ip), user_id(0), connect_time(time(nullptr)), is_logged_in(false) {}   //构造函数
};

class ClientManager {
public:
    ClientManager();
    ~ClientManager() = default;     
    
    bool addClient(int fd, const std::string& ip);                                  //添加客户端
    bool removeClient(int fd);                                                      //移除客户端            
    bool loginClient(int fd, const std::string& nickname, uint32_t& assigned_id);   //客户端登录
    
    ClientInfo* getClient(int fd);                                          //通过fd获取客户端信息
    ClientInfo* getClientByUserId(uint32_t user_id);                        //通过用户ID获取客户端信息
    std::vector<ClientInfo> getOnlineUsers();                               //获取在线用户列表
    size_t getOnlineCount() const;                                          //获取在线用户数量
    
private:
    std::unordered_map<int, ClientInfo> clients_;                           // 客户端映射表
    mutable std::mutex clients_mutex_;                                      // 保护客户端映射表的互斥锁      
    std::atomic<uint32_t> next_user_id_{1000};                              // 下一个分配的用户ID
};

#endif