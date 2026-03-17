import socket
import ipaddress
import threading
from queue import Queue

# ================= CONFIGURAÇÃO =================

TIMEOUT = 1
THREADS = 100

def expand_ports():
    ports = {
        # Web / Admin
        80: "HTTP",
        81: "HTTP Alt",
        82: "HTTP Alt",
        83: "HTTP Alt",
        443: "HTTPS",
        8080: "HTTP Alt",
        8283: "HTTP Alt",
        8443: "HTTPS Alt",
        8888: "HTTP Alt",

        # Streaming
        554: "RTSP",
        8554: "RTSP Alt",
        10554: "RTSP Alt",
        1935: "RTMP",
        9000: "Streaming Proprietário",

        # Fabricantes
        8000: "Hikvision SDK",
        8200: "Hikvision Stream",
        37777: "Dahua / Intelbras",
        37778: "Dahua Stream",
        34567: "Dahua / XiongMai CMS",

        # ONVIF
        8899: "ONVIF Control",
        3702: "ONVIF Discovery",

        # Acesso remoto / manutenção
        21: "FTP",
        22: "SSH",
        23: "Telnet",
        69: "TFTP",
        3389: "RDP",
        5900: "VNC",

        # Infraestrutura
        53: "DNS",
        123: "NTP",
        161: "SNMP",
        162: "SNMP Trap",
        500: "ISAKMP",
        111: "RPC",
        2049: "NFS",

        # Windows / legado
        137: "NetBIOS",
        138: "NetBIOS",
        139: "NetBIOS",
    }

    # Ranges importantes
    for p in range(5000, 5006):
        ports[p] = "RTP Stream"

    for p in range(6970, 7000):
        ports[p] = "RTP Stream"

    return ports


CAMERA_PORTS = expand_ports()

# ================= ONVIF =================

ONVIF_MULTICAST = "239.255.255.250"
ONVIF_PORT = 3702

ONVIF_MESSAGE = b"""<?xml version="1.0" encoding="UTF-8"?>
<e:Envelope xmlns:e="http://www.w3.org/2003/05/soap-envelope"
xmlns:w="http://schemas.xmlsoap.org/ws/2004/08/addressing"
xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery">
<e:Header>
<w:MessageID>uuid:scanner</w:MessageID>
<w:To>urn:schemas-xmlsoap-org:ws:2005:04:discovery</w:To>
<w:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</w:Action>
</e:Header>
<e:Body>
<d:Probe>
<d:Types>dn:NetworkVideoTransmitter</d:Types>
</d:Probe>
</e:Body>
</e:Envelope>
"""

# ================= VARIÁVEIS =================

queue = Queue()
lock = threading.Lock()
found_devices = {}

# ================= FUNÇÕES =================

def get_local_network():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    finally:
        s.close()

    network = ipaddress.ip_network(f"{local_ip}/24", strict=False)
    return local_ip, network

def onvif_discovery():
    print("[*] Executando descoberta ONVIF...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(3)

    try:
        sock.sendto(ONVIF_MESSAGE, (ONVIF_MULTICAST, ONVIF_PORT))
        while True:
            _, addr = sock.recvfrom(4096)
            ip = addr[0]
            with lock:
                found_devices.setdefault(ip, {"onvif": True, "ports": []})
    except socket.timeout:
        pass
    finally:
        sock.close()

def scan_port(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(TIMEOUT)
        s.connect((str(ip), port))
        s.close()

        with lock:
            found_devices.setdefault(str(ip), {"onvif": False, "ports": []})
            found_devices[str(ip)]["ports"].append(port)
    except:
        pass

def worker():
    while not queue.empty():
        ip, port = queue.get()
        scan_port(ip, port)
        queue.task_done()

def port_scan(network):
    print("[*] Executando scan de portas de câmeras...")
    for ip in network.hosts():
        for port in CAMERA_PORTS:
            queue.put((ip, port))

    for _ in range(THREADS):
        t = threading.Thread(target=worker)
        t.daemon = True
        t.start()

    queue.join()

# ================= MAIN =================

def main():
    local_ip, network = get_local_network()

    print("\n=== IP CAM AUTO SCANNER ===")
    print(f"IP local detectado : {local_ip}")
    print(f"Rede detectada    : {network}\n")

    onvif_discovery()
    port_scan(network)

    print("\n=== RESULTADO FINAL ===\n")

    if not found_devices:
        print("[-] Nenhuma IP Cam encontrada.")
        return

    for ip, info in found_devices.items():
        print(f"[+] Dispositivo encontrado: {ip}")

        if info["onvif"]:
            print("    • ONVIF: ATIVO")

        if info["ports"]:
            print("    • Portas abertas:")
            for p in sorted(info["ports"]):
                print(f"        - {p} ({CAMERA_PORTS.get(p, 'Desconhecida')})")

        if info["onvif"] or any(p in info["ports"] for p in [554, 37777, 8000, 34567]):
            print("    ✔ Classificação: PROVÁVEL IP CAMERA")
        else:
            print("    ⚠ Classificação: Dispositivo suspeito")

        print()

    print("[✔] Scan finalizado.")

if __name__ == "__main__":
    main()
