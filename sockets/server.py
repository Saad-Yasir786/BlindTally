import ipaddress
import socket
import sys
import threading

PORT = 9000
IDLE = 60
lock = threading.Lock()


def log(*a):
    with lock:
        print(*a, flush=True)


def parse_ip(text):
    try:
        ip = ipaddress.ip_address(text)
    except ValueError:
        return None
    return str(ip) if ip.version == 4 else None


def own_ips():
    ips = {"127.0.0.1"}
    try:
        for r in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(r[4][0])
    except OSError:
        pass
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
    except OSError:
        pass
    finally:
        s.close()
    return ips


def kind(ip, mine):
    loop = ipaddress.ip_address(ip).is_loopback
    return "LOCAL" if loop or ip in mine else "REMOTE"


def handle(conn, addr, mine):
    ip, port = addr[0], addr[1]
    log(f"client connected {ip}:{port}")
    try:
        conn.settimeout(IDLE)
        msg = conn.recv(1024).decode("utf-8", errors="replace").strip()
        ans = kind(ip, mine)
        log(f"client ip seen {ip}:{port} sent {msg[:100]!r} -> {ans}")
        conn.sendall(ans.encode())
        while conn.recv(1024):
            pass
    except OSError:
        pass
    finally:
        conn.close()
        log(f"client closed {ip}:{port}")


def main():
    if len(sys.argv) not in (2, 3):
        print("usage: python server.py <bind_ip> [server_ip]")
        sys.exit(1)
    host = parse_ip(sys.argv[1])
    if host is None:
        print("bind_ip must be an ipv4 address like 127.0.0.1 or 0.0.0.0")
        sys.exit(1)
    mine = own_ips()
    if len(sys.argv) == 3:
        extra = parse_ip(sys.argv[2])
        if extra is None:
            print("server_ip must be an ipv4 address")
            sys.exit(1)
        mine.add(extra)

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if sys.platform != "win32":
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((host, PORT))
    except OSError as e:
        print("cannot bind:", e.strerror or e)
        sys.exit(1)
    srv.listen(5)
    print(f"listening on {host}:{PORT}")
    print("own ips:", ", ".join(sorted(mine)))

    try:
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle, args=(conn, addr, mine), daemon=True).start()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        srv.close()


if __name__ == "__main__":
    main()
