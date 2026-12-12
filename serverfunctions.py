def startDownload(conn, file, fileSize):
    received = 0
    with open(f"received_files\{file['fileName']}", "wb") as f:
        while received < fileSize:
            chunk = conn.recv(min(65536, fileSize - received))
            if not chunk:
                raise ConnectionError("Transfer interrupted")
            f.write(chunk)
            received += len(chunk)
            
def resumeDownload(conn, file, remainingBytes):
        received = 0
        with open(f"received_files\{file['fileName']}", "ab") as f:    
            
            while received < remainingBytes:
                chunk = conn.recv(min(65536, remainingBytes - received))
                if not chunk:
                    raise ConnectionError("Transfer interrupted")
                f.write(chunk)
                received += len(chunk)