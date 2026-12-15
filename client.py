import socket
import json
import os
from collections import deque

HOST = "127.0.0.1"
PORT = 8080

userInput = ""
menuOption = ""

metadata = []

while True:
    menuOption = input("1 - Single/Multi Upload\n2 - Folder Upload\n3 - Request File List from Server\n4 - Exit Program\n")
    if menuOption == "4":
        break
    if menuOption == "1":
        while True:
            userInput = input("Please enter the names of the files you want to send to the server\n")
            if userInput == "q":
                break
            
            try:
                with open(userInput, "rb") as f:
                    fileName = os.path.basename(userInput)
                    fileSize = os.path.getsize(userInput) 
                    metadata.append({"fileName": fileName, "fileSize": fileSize, "uploadType": "single"})
            except FileNotFoundError:
                print("File not found")
    elif menuOption == "2":
        # batch send all the contents of a folder option
        # fetch the file list from a given directory
        folder = input("Please enter name of folder (entire contents will be sent to the server)\n")
        fileList = os.listdir(folder)
        # compile and prepare the metadata for the server to check
        for file in fileList:
            metadata.append({"fileName": file, "fileSize": os.path.getsize(f"test_folder\{file}"), "uploadType": "folder"})

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    
    client.sendall(menuOption.encode())

    if menuOption != "3":
        
        header = (json.dumps(metadata) + "\n").encode("utf-8")

        client.sendall(header)

        response = client.recv(1024)

        if response == b"metadatainvalid":
            print("Issue sending metadata, please send files again")
            
        elif response == b"metadatavalid":
                print("\nMetadata accepted by server, starting file transfer\n")
                
                for file in metadata:
                    response = client.recv(1024)
                    
                    if response == b"newfile":
                        print(f"Sending {file['fileName']}...\n")
                        
                        with open(file['fileName'], "rb") as f:
                            client.sendfile(f)
                            
                    elif response == b"fileexists":
                        print(f"FILE ALREADY ON SERVER:\n{file['fileName']} already exists on the server")
                        
                        response = client.recv(1024)
                        fileMetadata = json.loads(response.decode("utf-8"))
                    
                        serverSideFileSize = fileMetadata['fileSize']
                        actualFileSize = file['fileSize']

                        # need to send bytes startFromBytes to the actual file size
                        startFromBytes = serverSideFileSize
                        remainingBytes = actualFileSize - startFromBytes
                        print(f"Server reports it already has: {serverSideFileSize}B, attempting to sending remaining {remainingBytes}B\n")
                    
                        if remainingBytes > 0:
                            with open(f"{fileMetadata['fileName']}", "rb") as f:
                                # f.seek will manually seek to where you need to go
                                # f.seek(startFromBytes)
                                # can also provide offset to sendfile() to seek for you and sending x amount of remaining bytes
                                client.sendfile(f, offset=startFromBytes, count=remainingBytes)
                                
                    elif response == b"folderuploadready":
                        # here we need to allow items that already exist on the server
                        # to be skipped, or if they are incomplete then the client
                        # needs to send only the missing bytes
                        with open(f"test_folder\{file['fileName']}", "rb") as f:
                            
                            client.sendfile(f)
                            
                            response = client.recv(1024)
                            
                            if response == b"fileuploadsuccess":
                                print(f"Successfully uploaded {file['fileName']}\n")
                                
                    elif response == b"folderfileexists":
                        print(f"{file['fileName']} already exists on server...")
                        
        metadata.clear()
        
    # if menu option == 3
    else:
        print("Client has selected option 3")
        
        response = client.recv(1024)
        
        for file in json.loads(response.decode("utf-8")):
            print(file)
        