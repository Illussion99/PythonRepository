#!/usr/bin/env python3

import struct
from scapy.all import *


def mac_to_bytes(mac_str):
        return bytes(int(x, 16) for x in mac_str.split(':'))


class EthernetFrame:
    def __init__(self, source_mac):
        self._destination_mac = "01:00:0C:CC:CC:CC"
        self._source_mac = source_mac
        self._length = 0
        self._payload = None

    def add_payload(self, payload):
        self._payload = payload

    def to_bytes(self):
        frame = mac_to_bytes(self._destination_mac) + mac_to_bytes(self._source_mac)

        if self._payload:
            payload_bytes = self._payload.to_bytes()
            self._length = len(payload_bytes)
            frame += struct.pack('!H', self._length) + payload_bytes

        return frame


class LLC():
    def __init__(self):
        self._dsap = 0xAA
        self._ssap = 0xAA
        self._control = 0x03
        self._oui = b"\x00\x00\x0C"
        self._pid = b"\x20\x00"
        self._payload = None

    def add_payload(self, payload):
            self._payload = payload

    def to_bytes(self):
        return struct.pack("!3B", self._dsap, self._ssap, self._control) + self._oui + struct.pack("!H", len(self._pid))+ self._payload.to_bytes()


class CDP():
    def __init__(self):
        self._version = 1
        self.ttl = 180
        self._checksum = 0
        self._tlv = list()

    def add_tlv(self, tlv):
        self._tlv.append(tlv)

    def add_tlv_list(self, tlv_list):
        self._tlv.extend(tlv_list)
   
    def to_bytes(self):
        return struct.pack("!2BH", self._version, self.ttl, self._checksum) + b"".join([tlv.to_bytes() for tlv in self._tlv])


class TLV():
    def __init__(self, tlv_type):
        self._tlv_type = tlv_type
        self._length = 4

    def to_bytes(self):
        return struct.pack('!2H', self._tlv_type, self.length)


class TLV_device_id(TLV):
    def __init__(self, hostname):
        super().__init__(tlv_type=0x0001)
        self._hostname = hostname
        self._length += len(hostname)

    def to_bytes(self):
        return super().to_bytes() + self._hostname.encode("utf-8")


class TLV_software_version(TLV_device_id):
    def __init__(self, version):
        super().__init__(hostname=version)
        self._tlv_type = 0x0005

    def to_bytes(self):
        return super().to_bytes()


class TLV_platform(TLV_device_id):
    def __init__(self):
        super().__init__(hostname="Python")
        self._tlv_type = 0x0006

    def to_bytes(self):
        return super().to_bytes()


class TLV_capabilities(TLV):
    def __init__(self, router=False, switch=False, host=True):
        super().__init__(tlv_type=0x0004)
        self._length += 4
        self._router = router
        self._switch = switch
        self._host = host

    def to_bytes(self):
        capabilities = 0

        if self._router:
            capabilities |= 0x01
        if self._switch:
            capabilities |= 0x02
        if self._host:
            capabilities |= 0x04
        
        return super().to_bytes() + struct.pack('!I', capabilities)

if __name__ == "__main__":

    # zaklady
    eth = EthernetFrame("01:02:03:04:05:06")
    llc = LLC()
    cdp = CDP()
    tlvs = list()

    # vytvaranie tlvs
    device_id = TLV_device_id("Device1")
    tlvs.append(device_id)

    capabilities = TLV_capabilities()
    tlvs.append(capabilities)

    software_version = TLV_software_version("24H2")
    tlvs.append(software_version)

    platform = TLV_platform()
    tlvs.append(platform)

    # pridavanie payloadov
    cdp.add_tlv_list(tlvs)
    llc.add_payload(CDP())
    eth.add_payload(LLC())

    bytes_to_send = eth.to_bytes()

    IFACES.show()
    iface = IFACES.dev_from_index(int(input("Enter interface index to send packet: ")))

    socket = conf.L2socket(iface=iface)
    socket.send(bytes_to_send)
    socket.close()