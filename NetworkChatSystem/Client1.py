import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("127.0.0.1", 5555))

while True:
    message = input("Client 1's message : ")
    client.send(message.encode())

    reply = client.recv(1024).decode()

    if not reply:
        print("Server disconnected")
        break
    
    print("Server says : ", reply)

client.close()