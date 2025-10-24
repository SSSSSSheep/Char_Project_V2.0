# 创建构建目录
mkdir -p build
cd build

echo "Building Chat Server..."
g++ -std=c++11 -I../src/common -I../src/server \
    ../src/server/server_main.cpp \
    ../src/server/ChatServer.cpp \
    ../src/server/ClientManager.cpp \
    ../src/server/MessageHandler.cpp \
    -o chat_server -pthread

echo "Building Chat Client..."
g++ -std=c++11 -I../src/common -I../src/client \
    ../src/client/client_main.cpp \
    ../src/client/ChatClient.cpp \
    -o chat_client -pthread

echo "Build completed!"
echo "Run server: ./chat_server"
echo "Run client: ./chat_client"
