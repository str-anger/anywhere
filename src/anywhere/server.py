import socket, time, sys
import threading
import atexit
from typing import Callable
from queue import Queue
import urllib3
import urllib3.connection
import time

BUFFER_SIZE = 1024
CLIENTS: dict[int, socket.socket] = {}
PORT = 8787
EVENT_WE_ARE_DONE = threading.Event()

REQUESTS_QUEUE = Queue()

def echo(file_id: int, sock: socket.socket, data: bytes):
    if not data:
        return
    print(">> ", data)
    sent = sock.send(data)
    while sent < len(data):
        sent += sock.send(data[sent:])


def listen(port: int):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("", port))
    sock.listen()
    while not EVENT_WE_ARE_DONE.is_set():
        conn, addr = sock.accept()
        print(f"{addr[0]}:{addr[1]} connected")
        CLIENTS[conn.fileno()] = conn


def read_and_process(callable: Callable):
    while not EVENT_WE_ARE_DONE.is_set():
        for file_id, sock in CLIENTS.items():
            if not REQUESTS_QUEUE.empty():
                method, url, headers, body = REQUESTS_QUEUE.get()
                conn = urllib3.connection.HTTPConnection("example.com")

                conn.sock = sock
                conn._connected = True
                conn.request(method, url, body, headers)
                
                response = conn.getresponse()
                print(response.status)
                print(response.read())


if __name__ == '__main__':
    threading.Thread(None, listen, args=(PORT,), daemon=True).start()
    threading.Thread(None, read_and_process, args=(echo,), daemon=True).start()
    atexit.register(EVENT_WE_ARE_DONE.set)
    print(f"Started the example client app @ *:{PORT}")
    while True:
        time.sleep(2)
        REQUESTS_QUEUE.put(("GET", "/", {"Authorization": "token 234"}, ""))
    input()
