import socket
import threading
import os

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 5555))

username = input("Enter username: ")
client.send((username + "\n").encode())


# 🔹 receive full line safely
def recv_line(sock):
    data = b""
    while not data.endswith(b"\n"):
        chunk = sock.recv(1)
        if not chunk:
            break
        data += chunk
    return data.decode().strip()


def receive():
    while True:
        try:
            message = recv_line(client)

            if message.startswith("/receive"):
                parts = message.split(" ", 2)
                filename = parts[1]
                filesize = int(parts[2])

                with open("received_" + filename, "wb") as f:
                    remaining = filesize

                    while remaining > 0:
                        chunk = client.recv(min(1024, remaining))
                        if not chunk:
                            break
                        f.write(chunk)
                        remaining -= len(chunk)

                print(f"✅ File received: {filename}")

            else:
                print(message)

        except:
            print("❌ Disconnected from server")
            break


def send():
    while True:
        message = input()

        if message.startswith("/send"):
            parts = message.split(" ", 2)

            if len(parts) < 3:
                print("Usage: /send username filepath")
                continue

            filepath = parts[2]

            if not os.path.exists(filepath):
                print("File not found")
                continue

            filesize = os.path.getsize(filepath)
            filename = os.path.basename(filepath)

            # send command
            client.send(f"/send {parts[1]} {filename} {filesize}\n".encode())

            # send file
            with open(filepath, "rb") as f:
                while True:
                    chunk = f.read(1024)
                    if not chunk:
                        break
                    client.send(chunk)

        else:
            client.send((message + "\n").encode())


threading.Thread(target=receive, daemon=True).start()
threading.Thread(target=send, daemon=True).start()

while True:
    pass