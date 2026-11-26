#!/usr/bin/env python3

import struct
from scapy.all import *


def mac_to_bytes(mac_str):
    return bytes.fromhex(mac_str.replace(":", ""))


def cdp_checksum(data: bytes) -> int:
    """Vypočíta 16-bitový one's complement checksum pre CDP."""
    if len(data) % 2:
        data += b"\x00"

    s = 0
    for i in range(0, len(data), 2):
        s += (data[i] << 8) | data[i + 1]
        s = (s & 0xFFFF) + (s >> 16)

    return (~s) & 0xFFFF


class Eth_frame:
    def __init__(self, src_mac):
        self._dst_mac = "01:00:0C:CC:CC:CC"
        self._src_mac = src_mac
        self._length = 0
        self._payload = None

    def add_payload(self, payload):
        self._payload = payload

    def to_bytes(self):
        out = mac_to_bytes(self._dst_mac)
        out += mac_to_bytes(self._src_mac)

        payload_bytes = self._payload.to_bytes()
        self._length = len(payload_bytes)

        out += struct.pack("!H", self._length)
        out += payload_bytes
        return out


class LLC:
    def __init__(self):
        self._dsap = 0xAA
        self._ssap = 0xAA
        self._ctrl = 0x03
        self._oui = "00000C"
        self._pid = 0x2000
        self._payload = None

    def add_payload(self, payload):
        self._payload = payload

    def to_bytes(self):
        out = struct.pack("!BBB", self._dsap, self._ssap, self._ctrl)
        out += mac_to_bytes(self._oui)
        out += struct.pack("!H", self._pid)
        out += self._payload.to_bytes()
        return out


class CDP:
    def __init__(self):
        self._version = 1
        self._ttl = 180
        self._checksum = 0
        self._payload = []

    def add_payload(self, payload):
        self._payload.append(payload)

    def to_bytes(self):
        payload = b"".join(tlv.to_bytes() for tlv in self._payload)

        # checksum sa počíta s nulovým checksum poľom
        header_zero = struct.pack("!BBH", self._version, self._ttl, 0)
        checksum = cdp_checksum(header_zero + payload)

        return struct.pack("!BBH", self._version, self._ttl, checksum) + payload


class TLV:
    def __init__(self, tlv_type):
        self._type = tlv_type
        self._length = 4

    def to_bytes(self):
        return struct.pack("!HH", self._type, self._length)


class TLV_device_id(TLV):
    def __init__(self, hostname):
        super().__init__(0x0001)
        self._hostname = hostname.encode()
        self._length += len(self._hostname)

    def to_bytes(self):
        out = super().to_bytes()
        out += self._hostname
        return out


class TLV_software(TLV_device_id):
    def __init__(self, version):
        super().__init__(version)
        self._type = 0x0005

    def to_bytes(self):
        return super().to_bytes()


class TLV_platform(TLV_device_id):
    def __init__(self):
        super().__init__("Python")
        self._type = 0x0006

    def to_bytes(self):
        return super().to_bytes()


class TLV_capabilities(TLV):
    def __init__(self, router=False, switch=False, host=True):
        super().__init__(0x0004)
        self._length += 4
        self._router = router
        self._host = host
        self._switch = switch

    def to_bytes(self):
        out = super().to_bytes()

        cap = 0
        if self._router:
            cap |= 1 << 0
        if self._switch:
            cap |= 1 << 3
        if self._host:
            cap |= 1 << 4

        out += struct.pack("!I", cap)
        return out


if __name__ == "__main__":
    iface = conf.iface

    # použi MAC adresu zvoleného rozhrania
    src_mac = iface.mac if hasattr(iface, "mac") else get_if_hwaddr(iface)

    eth = Eth_frame(src_mac)
    llc = LLC()
    cdp = CDP()

    device_id = TLV_device_id("Win11")
    cdp.add_payload(device_id)

    cap = TLV_capabilities()
    cdp.add_payload(cap)

    sw_ver = TLV_software("24H2")
    cdp.add_payload(sw_ver)

    platform = TLV_platform()
    cdp.add_payload(platform)

    llc.add_payload(cdp)
    eth.add_payload(llc)

    bytes_to_send = eth.to_bytes()

    sock = conf.L2socket(iface=iface)
    sock.send(bytes_to_send)
    sock.close()