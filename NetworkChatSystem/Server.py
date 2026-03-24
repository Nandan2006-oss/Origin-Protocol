import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")
clients = {}

def broadcast(conn, message):
    
    if conn != None:
        for client in clients:
            try:
                reply = f"{clients[conn]} says : {message}"
                if client != conn:
                    client.send(reply.encode())
            except:
                if client in clients:
                    del clients[client]
                client.close()
    else:
        for client in clients:
            client.send(message.encode())



def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected")

    while True:
        try:
            message = conn.recv(1024).decode()
            if not message:
                break
            print(f"[{clients[conn]}] says: {message}")

            parts = message.split(" ", 2)
            if message.startswith("/msg"):
                if len(parts) < 3:
                    conn.send("Invalid format. Use: /msg username message".encode())
                    continue
                private_msg = f"[PRIVATE] {clients[conn]}: {parts[2]}"
                found = False

                for client, user in clients.items():
                    if user == parts[1]:
                        found = True
                        client.send(private_msg.encode())

                if not found:
                    conn.send("User not found".encode())
            else:
                broadcast(conn, message)
        except:
            break

    username = clients[conn]
    print(f"{username} has disconnected")
    broadcast(None, f"{username} left the chat")
    if conn in clients:
        del clients[conn]
    conn.close()

while True:
    conn, addr = server.accept()
    username = conn.recv(1024).decode()
    clients[conn] = username
    broadcast(None, f"{username} joined the chat")

    thread = threading.Thread(target=handle_client, args=(conn, addr))
    thread.start()

    print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")