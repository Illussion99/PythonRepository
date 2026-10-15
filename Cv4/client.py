#!/usr/bin/env python3

from protocol import Protocol, ProcotolType, PORT
import socket as s

SERVER_IP = "127.0.0.1"
# SERVER_IPV6 = "::1"

if __name__ == "__main__":

    print("Welcome to PvST Chat Client.")
    login = input("Enter your nickname: ")

    socket = s.socket(s.AF_INET, s.SOCK_STREAM)
    socket.connect((SERVER_IP, PORT))

    protocol = Protocol(login)
    socket.send(protocol.login().encode())

    while True:

        print(
            "\n' - /q' to end session" +
            "\n' - /u' to receive user list" +
            "\nEnter message to send\n"
            )

        message = input(">>> ")

        if message[0] == "/":

            if message[1] == "q":
                socket.send(protocol.logout().encode())
                print("Ending session...\n")
                break

            if message[1] == "u":
                socket.send(protocol.return_users().encode())
                binary_message = socket.recv(10000)
                parsed_message = protocol.parse_string(binary_message.decode())

                if parsed_message != None:

                    if parsed_message[0] == ProcotolType.USERS:
                        print("Logged in users:\n" + parsed_message[1])
                        continue

                    print("\nERROR! Unable to receive user list.\n")
                    continue

        socket.send(protocol.send_message(message).encode())

    socket.close()
