import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")

clients = {}


# 🔹 receive full line safely
def recv_line(conn):
    data = b""
    while not data.endswith(b"\n"):
        chunk = conn.recv(1)
        if not chunk:
            break
        data += chunk
    return data.decode().strip()


def broadcast(sender_conn, message):
    for client in list(clients):
        try:
            if sender_conn:
                reply = f"{clients[sender_conn]}: {message}\n"
                if client != sender_conn:
                    client.send(reply.encode())
            else:
                client.send((message + "\n").encode())
        except:
            client.close()
            del clients[client]


def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr}")

    while True:
        try:
            message = recv_line(conn)

            if not message:
                break

            print(f"[{clients.get(conn, 'Unknown')}] {message}")

            parts = message.split(" ", 2)

            # 🔹 PRIVATE MESSAGE
            if message.startswith("/msg"):
                if len(parts) < 3:
                    conn.send("Usage: /msg username message\n".encode())
                    continue

                target = parts[1]
                msg = parts[2]

                found = False
                for client, user in clients.items():
                    if user == target:
                        client.send(f"[PRIVATE] {clients[conn]}: {msg}\n".encode())
                        found = True

                if not found:
                    conn.send("User not found\n".encode())

            # 🔹 FILE TRANSFER
            elif message.startswith("/send"):
                parts = message.split(" ", 3)

                if len(parts) < 4:
                    conn.send("Usage: /send username filename size\n".encode())
                    continue

                target_user = parts[1]
                filename = parts[2]
                filesize = int(parts[3])

                found = False

                for client, user in clients.items():
                    if user == target_user:
                        found = True

                        # notify receiver
                        client.send(f"/receive {filename} {filesize}\n".encode())

                        # forward file
                        remaining = filesize
                        while remaining > 0:
                            chunk = conn.recv(min(1024, remaining))
                            if not chunk:
                                break
                            client.send(chunk)
                            remaining -= len(chunk)

                if not found:
                    conn.send("User not found\n".encode())

            # 🔹 NORMAL MESSAGE
            else:
                broadcast(conn, message)

        except:
            break

    username = clients.get(conn, "Unknown")
    print(f"{username} disconnected")

    del clients[conn]
    broadcast(None, f"{username} left the chat")

    conn.close()


# 🔹 MAIN LOOP
while True:
    conn, addr = server.accept()

    username = recv_line(conn)
    clients[conn] = username

    broadcast(None, f"{username} joined the chat")

    thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
    thread.start()

    print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")