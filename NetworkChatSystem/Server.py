import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")
clients = []

def broadcast(sender, message):
    reply = f"{sender} says : {message}"
    
    for client in clients[:]:
        try:
            client.send(reply.encode())
        except:
            if client in clients:
                clients.remove(client)
            client.close()


def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected")

    while True:
        try:
            message = conn.recv(1024).decode()
            if not message:
                break
            print(f"[{addr}] says: {message}")
            broadcast(addr, message)
        except:
            break

    print(f"[DISCONNECTED] {addr}")
    if conn in clients:
        clients.remove(conn)
    conn.close()

while True:
    conn, addr = server.accept()
    clients.append(conn)

    thread = threading.Thread(target=handle_client, args=(conn, addr))
    thread.start()

    print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")