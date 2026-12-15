import socket
import json
import os
from datetime import datetime
from serverfunctions import *

HOST = "127.0.0.1"
PORT = 8080
MAX_HEADERSIZE = 1024
SERVER_FILE_DIRECTORY = "received_files\\"

log = []

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind((HOST, PORT))
server.listen()

print("Waiting on a connection")

while True:
    conn, addr = server.accept()
    
    menuOption = conn.recv(1)
    
    # print(menuOption.decode())
    
    if menuOption.decode() != "3":
    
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
            # the size of the file on the server NOT the client
            fileSizeOnClient = file['fileSize']
            fileSaved = False
            
            if file["uploadType"] == "single":
                if os.path.exists(f"received_files\{file['fileName']}"):
                    # file already exists
                    fileSizeOnServer = os.path.getsize(f"received_files\{file['fileName']}")   
                    
                    # sends back a header with file info on the server
                    # client to check and send missing bytes
                    conn.sendall(b"fileexists")
                    
                    # header
                    metadata = {
                        "fileName": file['fileName'],
                        "fileSize": fileSizeOnServer
                    }
                    
                    # convert to json and sent
                    header = json.dumps(metadata).encode("utf-8")
                    conn.sendall(header)
                    
                    # waits for the client to send back the remaining bytes
                    resumeDownload(conn, file, fileSizeOnClient - fileSizeOnServer)
                    fileSaved = True

                else:
                    conn.sendall(b"newfile")
                    startDownload(conn, file, fileSizeOnClient)
                    fileSaved = True

            if file["uploadType"] == "folder":
                print(f"Receiving {file['fileName']} from client...")
                if os.path.exists(f"received_files\{file['fileName']}"):
                    print(f"{file['fileName']} already exists on server... sending folderfileexists response")
                    conn.sendall(b"folderfileexists")
                # TO ADD:
                # files that exist should only be sent if the differ
                # from the file on the client (e.g. incomplete) and/or
                # need to be resumed
                else:
                    conn.sendall(b"folderuploadready")
                    
                    startDownload(conn, file, fileSizeOnClient)
                    
                    conn.sendall(b"fileuploadsuccess")
                    fileSaved = True

            with open("received_files\log.txt", "a") as log:
                
                log.write(f"Received connection from client at {datetime.now()}. Client attempted to send: {file['fileName']}, {file['fileSize']}B. Success: {fileSaved}\n")
    else:
        serverFileList = []
        for file in os.listdir(SERVER_FILE_DIRECTORY):
            serverFileList.append(file)
        jsonServerFileList = json.dumps(serverFileList).encode("utf-8")
        conn.sendall(jsonServerFileList)