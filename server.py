import socket
import json
import time
import hashlib
import os
from functions import *

HOST = "127.0.0.1"
PORT = 8080

sha256 = hashlib.sha256()
hashMatched = False

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen()

print("Waiting on a connection")

while True:
    conn, addr = server.accept()
    disconnected = False

    while True:
        headerBytes = bytearray()
        while not headerBytes.endswith(b"\n"):
            byte = conn.recv(1)
            if not byte:
                disconnected = True
                break
            headerBytes.extend(byte)
        if disconnected:
            break
            
        metadata = json.loads(headerBytes.decode("utf-8"))
        filename = metadata["filename"]
        filesize = metadata["filesize"]
        receivedHash = metadata["hash"]
        modifiedActualFileSize, unit = setFileUnit(filesize)

        # protocols:
        # server -> client: 
        # exists - file already on the server, don't process
        # receive - file acknowledged server will process

        if os.path.exists(f"received_files\{filename}"):
            conn.sendall(b"exists")
            continue
        else:
            conn.sendall(b"receive")
            received = 0
            with open(f"received_files\{filename}", "wb") as f:
                start = time.perf_counter()
                while received < filesize:
                    chunk = conn.recv(min(65536, filesize - received))
                    if not chunk:
                        raise ConnectionError("Transfer interrupted")
                    sha256.update(chunk)
                    f.write(chunk)
                    received += len(chunk)
                    progress = (received / filesize) * 100
                    print(f"\rReceiving {filename} / {modifiedActualFileSize:.2f}{unit}: {progress:.2f}%\n", end="", flush=True)

            end = time.perf_counter()
            print(f"Hash: {sha256.hexdigest()}")
            if sha256.hexdigest() == receivedHash:
                hashMatched = True
            conn.sendall(f"{filename} successfully received from client. Hash matched: {hashMatched}".encode())
            print(f"\nReceived file: Took {end - start:.2f} seconds")