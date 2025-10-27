import socket, time, sys
import threading

BUFFER_SIZE = 1024
CLIENTS: dict[int, socket.socket] = {}
clientCount = 0

def listen(port: int):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("", port))
    sock.listen()
    while True:
        conn, addr = sock.accept()
        print(f"{addr} connected")
        CLIENTS[conn.fileno()] = conn

def read_and_dump():
    for key, value in CLIENTS.items():
        data = b"x"
        while len(data) > 0:
            data = value.recv(BUFFER_SIZE)
            print(data, end="")

if __name__ == '__main__':
    threading.Thread(None, listen, args=(8787,)).start()
    threading.Thread(None, read_and_dump).start()
    input()
