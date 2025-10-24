#include "ClientManager.h"
#include <algorithm>

ClientManager::ClientManager() {
    next_user_id_ = 1000;
}

bool ClientManager::addClient(int fd, const std::string& ip) {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    
    if (clients_.find(fd) != clients_.end()) {
        return false; // 客户端已存在
    }
    
    clients_.emplace(fd, ClientInfo(fd, ip));
    return true;
}

bool ClientManager::removeClient(int fd) {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    return clients_.erase(fd) > 0;
}

bool ClientManager::loginClient(int fd, const std::string& nickname, uint32_t& assigned_id) {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    
    auto it = clients_.find(fd);
    if (it == clients_.end()) {
        return false;
    }
    
    // 检查昵称是否已被使用（待优化）
    for (const auto& client : clients_) {
        if (client.second.nickname == nickname && client.second.is_logged_in) {
            return false;
        }
    }               
    
    it->second.nickname = nickname;
    it->second.user_id = next_user_id_.fetch_add(1);    // 分配唯一用户ID
    it->second.is_logged_in = true;
    
    assigned_id = it->second.user_id;                   // 返回分配的用户ID
    return true;
}

ClientInfo* ClientManager::getClient(int fd) {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    auto it = clients_.find(fd);
    return it != clients_.end() ? &it->second : nullptr;
}

ClientInfo* ClientManager::getClientByUserId(uint32_t user_id) {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    
    // 通过用户ID查找客户端
    for (auto& client : clients_) {
        if (client.second.user_id == user_id && client.second.is_logged_in) {
            return &client.second;
        }
    }
    
    return nullptr;
}

std::vector<ClientInfo> ClientManager::getOnlineUsers() {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    std::vector<ClientInfo> online_users;
    
    // 收集所有已登录的客户端信息
    for (const auto& client : clients_) {
        if (client.second.is_logged_in) {
            online_users.push_back(client.second);
        }
    }
    
    return online_users;
}

size_t ClientManager::getOnlineCount() const {
    std::lock_guard<std::mutex> lock(clients_mutex_);
    size_t count = 0;
    
    for (const auto& client : clients_) {
        if (client.second.is_logged_in) {
            count++;
        }
    }
    
    return count;
}