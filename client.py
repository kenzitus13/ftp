import socket
import json
import os
import time
from collections import deque
from functions import *
import hashlib

HOST = "127.0.0.1"
PORT = 8080

userInput = ""
fileList = deque()

sha256 = hashlib.sha256()


while True:
    userInput = input("Please enter the names of the files you want to send to the server\n")
    if userInput == "q":
        break
    
    try:
        with open(userInput, "rb") as f:
            sha256.update(f.read())
            filename = os.path.basename(userInput)
            filesize = os.path.getsize(userInput)
            fileHash = sha256.hexdigest()
            fileList.append({"filename": filename, "filesize": filesize, "hash": fileHash})
    except FileNotFoundError:
        print("File not found\n")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

while fileList:
    
    currentFile = fileList.popleft()
    modifiedActualFileSize, unit = setFileUnit(currentFile["filesize"])

    with open(currentFile["filename"], "rb") as f:
        header = (json.dumps(currentFile) + "\n").encode("utf-8")
        client.sendall(header)
        
        data = client.recv(1024)
        if data == b"exists":
            print("File already on the server")
            continue            
        elif data == b"receive":
            print("Filename: ", currentFile["filename"], f"\nSize: {modifiedActualFileSize:.2f}{unit}\nHash: {sha256.hexdigest()}")

            start = time.perf_counter()
                            
            client.sendfile(f)        
            
            end = time.perf_counter()
            elapsed = end - start
            print(f"Sending complete. Took {end - start:.2f} seconds")
            print(f"Average transfer speed: {currentFile['filesize'] / 1024**2 / elapsed:.2f}MB/s")

            data = client.recv(1024).decode().strip()
            if data:
                print(data)

client.close()