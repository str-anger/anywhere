import http.client
import socket
import http
from http.server import BaseHTTPRequestHandler


BUFFER_SIZE = 16 * 1024
TIMEOUT = 100000

from io import BytesIO

class MyHTTPRequest(BaseHTTPRequestHandler):

    def __init__(self, sock: socket.socket):
        self.rfile = BytesIO(sock.recv(BUFFER_SIZE))
        self.raw_requestline = self.rfile.readline()
        self.error_code = self.error_message = None
        self.parse_request()  # this fills self.command, self.path, self.headers, etc.
        self.body = self._read_body()

    def _read_body(self):
        # Handle Content-Length
        length = self.headers.get('Content-Length')
        if length:
            return self.rfile.read(int(length))
        return b''


def connect(address: str, port: int):
    """
    Client application (one next to the service) opens the socket and starts
    listening for requests. If any come, these requests are forwarded to a
    local service.
    """
    print("> requesting to connect")
    sock = socket.create_connection((address, port), timeout=TIMEOUT)
    print("> connected. waiting and parsing request")
    request = MyHTTPRequest(sock)
    print("> request received")
    print(request.command, request.path)
    print(request.headers)
    print(request.body)
    sock.send(b"HTTP/1.1 200 OK\n\n")


if __name__ == "__main__":
    connect("127.0.0.1", 8787)
