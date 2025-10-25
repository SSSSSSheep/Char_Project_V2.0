#ifndef PROTOCOL_H
#define PROTOCOL_H

#include <cstdint>
#include <vector>
#include <string>
#include <chrono>
#include <cstring>
#include <stdexcept>

// 消息类型
enum MessageType {
    MSG_LOGIN = 1,      // 登录
    MSG_LOGOUT,         // 登出
    MSG_TEXT,           // 文本消息
    MSG_USER_LIST,      // 用户列表
    MSG_SYSTEM,         // 系统消息
    MSG_ERROR,           // 错误消息
    MSG_PRIVATE         // 私聊消息（新增）
    // 私聊消息格式约定为: "目标昵称:消息内容"
    // 例如: "user1:Hello, this is private message"
};

// 消息头 (固定16字节)
#pragma pack(push, 1)
struct MessageHeader {
    uint32_t msg_type;      // 消息类型
    uint32_t msg_length;    // 消息体长度
    uint32_t timestamp;     // 时间戳
    uint32_t user_id;       // 用户ID
    
};
#pragma pack(pop)

// 完整的消息类
class ChatMessage {
public:
    MessageHeader header;
    std::string body;
    
    ChatMessage() {
        memset(&header, 0, sizeof(header));
    }
    
    ChatMessage(MessageType type, uint32_t user_id, const std::string& content) {
        header.msg_type = type;
        header.msg_length = content.length();
        header.timestamp = std::chrono::duration_cast<std::chrono::seconds>(
            std::chrono::system_clock::now().time_since_epoch()).count();       //当前时间戳
        header.user_id = user_id;
        body = content;
    }
    
    // 序列化为字节流
    std::vector<char> serialize() const {
        std::vector<char> buffer(sizeof(MessageHeader) + body.size());
        memcpy(buffer.data(), &header, sizeof(MessageHeader));
        if (!body.empty()) {
            memcpy(buffer.data() + sizeof(MessageHeader), body.data(), body.size());
        }
        return buffer;
    }
    
    // 从字节流反序列化
    static ChatMessage deserialize(const char* data, size_t length) {
        ChatMessage msg;
        if (length < sizeof(MessageHeader)) {
            throw std::runtime_error("Invalid message length");
        }
        
        memcpy(&msg.header, data, sizeof(MessageHeader));
        
        if (msg.header.msg_length > 0 && length >= sizeof(MessageHeader) + msg.header.msg_length) {
            msg.body.assign(data + sizeof(MessageHeader), msg.header.msg_length);
        }
        
        return msg;
    }
};

#endif