import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")

conn, addr = server.accept()
print("Connected to : ", addr)

while True:
    message = conn.recv(1024).decode()

    if not message:
        print("Client disconnected")
        break

    print("Client says : ", message)

    reply = input("Server's message : ")
    conn.send(reply.encode())

conn.close()
server.close()