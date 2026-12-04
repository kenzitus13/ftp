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
        print(response)
        