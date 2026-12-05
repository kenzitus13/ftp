import socket
import json
import os
from collections import deque

HOST = "127.0.0.1"
PORT = 8080

userInput = ""

metadata = []

while True:
    userInput = input("Please enter the names of the files you want to send to the server\n")
    if userInput == "q":
        break
    
    try:
        with open(userInput, "rb") as f:
            fileName = os.path.basename(userInput)
            fileSize = os.path.getsize(userInput) 
            metadata.append({"fileName": fileName, "fileSize": fileSize})
    except FileNotFoundError:
        print("File not found")

header = (json.dumps(metadata) + "\n").encode("utf-8")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

client.sendall(header)

response = client.recv(1024)

if response == b"metadatainvalid":
    print("Issue sending metadata, please send files again")
elif response == b"metadatavalid":
    print("Metadata accepted by server, starting file transfer")
    response = client.recv(1024)
    if response == b"newfile":
        print("This is a new file")
        for file in metadata:
            with open(file['fileName'], "rb") as f:
                client.sendfile(f)
    elif response == b"fileexists":
        print("This file already exists, attempting to resume sending file...")
        response = client.recv(1024)
        fileMetadata = json.loads(response.decode("utf-8"))
        
        serverSideFileSize = fileMetadata['fileSize']
        actualFileSize = fileSize

        # need to send bytes startFromBytes to the actual file size
        startFromBytes = fileMetadata['fileSize']
        remainingBytes = fileSize - startFromBytes
        print(f"Server reports it already has: {serverSideFileSize}B, attempting to sending remaining {actualFileSize - serverSideFileSize}B")
        
        with open(f"{fileMetadata['fileName']}", "rb") as f:
            # f.seek will manually seek to where you need to go
            # f.seek(startFromBytes)
            # can also provide offset to sendfile() to seek for you and sending x amount of remaining bytes
            client.sendfile(f, offset=startFromBytes, count=remainingBytes)
        