import socket
import json
import time
import os

HOST = "127.0.0.1"
PORT = 8080
MAX_HEADERSIZE = 1024

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen()

print("Waiting on a connection")

while True:
    conn, addr = server.accept()
    headerBytes = bytearray()
    
    while not headerBytes.endswith(b"\n"):
        byte = conn.recv(1)
        if not byte:
            # if header is corrupt stop processing and close connection
            # send message back to client to inform
            conn.sendall(b"metadatainvalid")
            conn.close()
            raise ConnectionError("Interruption in transmission of data from Client")
        headerBytes.extend(byte)
    
    # metadata decoded, inform client, client to handle 
    decodedHeader = json.loads(headerBytes.decode("utf-8"))
    conn.sendall(b"metadatavalid")
    
    for file in decodedHeader:
        received = 0
        # can check if the file exists already here
        # and then resume sending
        if os.path.exists(f"received_files\{file['fileName']}"):
            # if the file already exists, find it and send back a header with what details
            # we have. The client should process this and then try and send back the bytes
            # that haven't been sent already
            conn.sendall(b"fileexists")
            fileSize = os.path.getsize(f"received_files\{file['fileName']}")
            # let client know what the server has
            metadata = {
                "fileName": file['fileName'],
                "fileSize": fileSize
            }
            # convert to json and sent
            header = json.dumps(metadata).encode("utf-8")
            conn.sendall(header)
            
            # can probably improve this section by adding
            # an acknowledgment from the client before processing
            # for now it works
            with open(f"received_files\{file['fileName']}", "ab") as f:    
                remainingBytes = file['fileSize'] - fileSize
                
                while received < remainingBytes:
                    chunk = conn.recv(min(65536, remainingBytes - received))
                    if not chunk:
                        raise ConnectionError("Transfer interrupted")
                    f.write(chunk)
                    received += len(chunk)
        else:
            conn.sendall(b"newfile")
            received = 0      
            with open(f"received_files\{file['fileName']}", "wb") as f:
                while received < file['fileSize']:
                    chunk = conn.recv(min(65536, file['fileSize'] - received))
                    if not chunk:
                        raise ConnectionError("Transfer interrupted")
                    f.write(chunk)
                    received += len(chunk)