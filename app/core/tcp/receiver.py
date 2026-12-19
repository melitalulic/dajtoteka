import os
import socket
from typing import Callable
from app.core.tcp.hash import HASH_SIZE, verify_chunk_hash

SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8080

BUFFER_SIZE = 1024
BUFFER_SIZE_FILE = 65536
BYTE_NUM = 8

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../")
)

SAVE_DIR = os.path.join(PROJECT_ROOT, "received_files")


class TCPReceiver:
    def __init__(
        self,
        on_file_request: Callable[[str, str], bool],
        save_dir: str = SAVE_DIR,
    ):
        self.on_file_request = on_file_request
        self.save_dir = save_dir

        os.makedirs(self.save_dir, exist_ok=True)

    @staticmethod
    def _receive_all_bytes(connection, size):
        chunks = []
        bytes_received = 0

        while bytes_received < size:
            chunk = connection.recv(min(size - bytes_received, 2048))

            if chunk == b'':
                raise RuntimeError("Socket connection broken")

            chunks.append(chunk)
            bytes_received += len(chunk)

        return b''.join(chunks)

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((SERVER_HOST, SERVER_PORT))

        server.listen(5)
        print(f"[*] Listening on {SERVER_HOST}:{SERVER_PORT}")

        try:
            connection, address = server.accept()

            print(
                f"[*] Accepted connection from "
                f"{address[0]}:{address[1]}"
            )

            with connection:
                self._handle_client(connection, address[0])

        finally:
            server.close()

    def _handle_client(self, connection, sender_ip):
        data = connection.recv(BUFFER_SIZE)

        if not data:
            return

        message = data.decode("utf-8")

        if message.startswith("FILE_REQUEST:"):
            filename = message.split(":", 1)[1]

            print(f"Zahtjev za prijenos datoteke: {filename}")

            accepted = self.on_file_request(filename, sender_ip)

            if accepted:
                connection.sendall(
                    f"File sharing accepted: {filename}".encode("utf-8")
                )
                print("File transfer accepted.")

                size_data = self._receive_all_bytes(
                    connection, BYTE_NUM
                )
                file_size = int.from_bytes(size_data, byteorder="big")

                print(f"File size: {file_size} bytes")

                save_path = os.path.join(self.save_dir, filename)

                received_size = 0

                with open(save_path, "wb") as file:
                    while received_size < file_size:
                        chunk_size = min(
                            BUFFER_SIZE_FILE,
                            file_size - received_size
                        )

                        expected_hash = self._receive_all_bytes(connection, HASH_SIZE)

                        data = self._receive_all_bytes(connection, chunk_size)

                        if not verify_chunk_hash(data, expected_hash):
                            raise RuntimeError("Chunk hash mismatch")

                        file.write(data)
                        received_size += len(data)

                if received_size == file_size:
                    print(
                        f"File '{filename}' successfully received."
                    )

            else:
                connection.sendall(
                    f"File sharing rejected: {filename}".encode("utf-8")
                )

        else:
            print("Invalid file request.")
