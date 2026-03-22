import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 5555))
server.listen()

print("Server is listening......")

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected")

    while True:
        try:
            message = conn.recv(1024).decode()
            if not message:
                break

            print(f"[{addr}] says: {message}")

            reply = input(f"Reply to {addr}: ")
            conn.send(reply.encode())

        except:
            break

    print(f"[DISCONNECTED] {addr}")
    conn.close()

while True:
    conn, addr = server.accept()

    thread = threading.Thread(target=handle_client, args=(conn, addr))
    thread.start()

    print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")