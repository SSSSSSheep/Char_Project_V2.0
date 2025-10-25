CXX = g++
CXXFLAGS = -std=c++14 -Wall -Wextra -pthread
INCLUDES = -Isrc/common

SERVER_SRCS = src/server/server_main.cpp \
              src/server/ChatServer.cpp \
              src/server/ClientManager.cpp \
              src/server/MessageHandler.cpp \
			  src/common/MessageLogger.cpp

CLIENT_SRCS = src/client/client_main.cpp \
              src/client/ChatClient.cpp \
			  src/common/MessageLogger.cpp

SERVER_OBJS = $(SERVER_SRCS:.cpp=.o)
CLIENT_OBJS = $(CLIENT_SRCS:.cpp=.o)

TARGET_SERVER = chat_server
TARGET_CLIENT = chat_client

all: $(TARGET_SERVER) $(TARGET_CLIENT)

$(TARGET_SERVER): $(SERVER_OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(SERVER_OBJS) $(INCLUDES)

$(TARGET_CLIENT): $(CLIENT_OBJS)
	$(CXX) $(CXXFLAGS) -o $@ $(CLIENT_OBJS) $(INCLUDES)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) $(INCLUDES) -c $< -o $@

clean:
	rm -f $(SERVER_OBJS) $(CLIENT_OBJS) $(TARGET_SERVER) $(TARGET_CLIENT)

.PHONY: all clean
