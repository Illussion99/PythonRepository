import socket
import struct
import ipaddress

DNS_SERVER = "1.1.1.1"
DNS_PORT = 53
BIND_PORT = 50000

# Header creation
transaction_id = 0x1234
flags = 0x0100
questions = 0x0001
answer = 0x0000
authoriy = 0x0000
additional = 0x0000

header = struct.pack("!6h", transaction_id, flags, questions, answer, authoriy, additional)

# Body

otazka = "www.kis.fri.uniza.sk"
labels = otazka.split(".")

body_of_query = b""

for label in labels:
    body_of_query += bytes([len(label)])

    for c in label:
        body_of_query += bytes([ord(c)])

body_of_query += bytes([0x00])

query_type = 0x0001
query_class = 0x0001

query_end = struct.pack("!2h", query_type, query_class)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


sock.bind(("0.0.0.0", BIND_PORT))


sock.sendto(header + body_of_query + query_end, (DNS_SERVER, DNS_PORT))

response, addr = sock.recvfrom(1024)

# Posledne 4 bajty
odpoved_IP = response[-4:]

print("Odpoved je " + str(ipaddress.ip_address(odpoved_IP)))