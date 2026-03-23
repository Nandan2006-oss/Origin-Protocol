import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")
clients = {}

def broadcast(conn, message):
    
    for client in clients:
        try:
            reply = f"{clients[conn]} says : {message}"
            if client != conn:
                client.send(reply.encode())
        except:
            if client in clients:
                del clients[client]
            client.close()


def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected")

    while True:
        try:
            message = conn.recv(1024).decode()
            if not message:
                break
            print(f"[{clients[conn]}] says: {message}")
            broadcast(conn, message)
        except:
            break

    print(f"[DISCONNECTED] {addr}")
    if conn in clients:
        del clients[conn]
    conn.close()

while True:
    conn, addr = server.accept()
    username = conn.recv(1024).decode()
    clients[conn] = username

    thread = threading.Thread(target=handle_client, args=(conn, addr))
    thread.start()

    print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")