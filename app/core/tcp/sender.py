import socket
import os

from app.core.tcp.hash import calculate_chunk_hash

SERVER_PORT = 8080

BUFFER_SIZE = 1024
BUFFER_SIZE_FILE = 65536
BYTE_NUM = 8


class TCPSender:
    def __init__(self, server_ip):
        self.server_ip = server_ip

    def send_file(self, file_path):
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        try:
            client.connect((self.server_ip, SERVER_PORT))

            filename = os.path.basename(file_path)
            message = f"FILE_REQUEST:{filename}"
            client.sendall(message.encode("utf-8"))

            response = client.recv(BUFFER_SIZE)
            response_message = response.decode("utf-8")
            print(response_message)

            if response_message.startswith("File sharing accepted:"):
                file_size = os.path.getsize(file_path)

                client.sendall(
                    file_size.to_bytes(BYTE_NUM, byteorder="big")
                )

                with open(file_path, "rb") as file:
                    while True:
                        data = file.read(BUFFER_SIZE_FILE)

                        if not data:
                            break

                        chunk_hash = calculate_chunk_hash(data)

                        client.sendall(chunk_hash)
                        client.sendall(data)

                print(f"File '{file_path}' successfully sent.")

        finally:
            client.close()
