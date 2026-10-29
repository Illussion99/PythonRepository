import threading as th
import socket as s

from protocol import Protocol, ProcotolType, PORT

HOST = "127.0.0.1"
clients = {}
lock = th.lock()

def handle_client(conn, addr):

    nick = None

    try:
        while True:

            data = conn.recv(10000)

            if not data:
                break

            parts = data.decode("utf-8").split("|", 2)

            if len(parts) < 2:
                continue

            try:
                message_type = ProcotolType(int(parts[0]))

            except ValueError:
                continue

            request_nick = parts[1]

            if len(parts) == 3:
                message_data = parts[2]

            else:
                message_data = ""

            if message_type == ProcotolType.LOGIN:
                if not request_nick or "|" in request_nick:
                    continue
                with lock:
                    if conn not in clients and request_nick not in clients.values():
                        clients[conn] = request_nick
                        nick = request_nick

                if nick != None:
                    print(f"Client {addr} logged in as '{nick}'")
                else:
                    print(f"Client {addr} failed to log in as '{request_nick}'")

            elif nick is None:
                continue

            elif message_type == ProcotolType.USERS:
                with lock:
                    user_list = "\n".join(clients.values())
                response = Protocol(nick).users(str(user_list))
                conn.sendall(response.encode("utf-8"))

            elif message_type == ProcotolType.MESSAGE:
                print(f"Client {addr} ({nick}) sent message: '{message_data}'")
                
            elif message_type == ProcotolType.LOGOUT:
                print(f"Client {addr} ({nick}) logged out")
                break

    except(ConnectionError, UnicodeDecodeError, OSError) as exc:
        print(f"Client {addr} disconnected unexpectedly: \n{exc}")

    finally:
        if nick != None:
            with lock:
                clients.pop(conn, nick)
        conn.close()

if __name__ == "__main__":

    server =  s.socket(s.AF_INET, s.SOCK_STREAM) 
    with s.socket(s.AF_INET, s.SOCK_STREAM) as server:

        server.setsockopt(s.SOL_SOCKET, s.SO_REUSEADDR, 1)
        server.bind(HOST, PORT)        
        server.listen()

        print(f"Listening on IP HOST '{HOST}:{PORT}'")

        try:
            while True:
                conn, addr = server.accept()
                th.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

        except KeyboardInterrupt:
            print("\nServer is turning off...")