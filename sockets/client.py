import ipaddress
import socket
import sys
import time

PORT = 9000


def main():
    if len(sys.argv) not in (2, 3, 4):
        print("usage: python client.py <server_ip> [message] [hold_seconds]")
        sys.exit(1)
    try:
        ip = ipaddress.ip_address(sys.argv[1])
        if ip.version != 4:
            raise ValueError
    except ValueError:
        print("server_ip must be an ipv4 address")
        sys.exit(1)
    ip = str(ip)
    msg = sys.argv[2] if len(sys.argv) > 2 else "hello"
    try:
        hold = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    except ValueError:
        hold = -1
    if not 0 <= hold <= 120:
        print("hold_seconds must be a number from 0 to 120")
        sys.exit(1)

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    try:
        s.connect((ip, PORT))
        me = s.getsockname()
        print(f"connected {me[0]}:{me[1]} -> {ip}:{PORT}")
        s.sendall(msg.encode()[:1024])
        print("reply:", s.recv(1024).decode("utf-8", errors="replace").strip())
        if hold:
            print(f"holding connection open for {hold}s")
            time.sleep(hold)
    except ConnectionRefusedError:
        print("Connection refused")
        sys.exit(1)
    except TimeoutError:
        print("timed out")
        sys.exit(1)
    except OSError as e:
        print("error:", e.strerror or e)
        sys.exit(1)
    finally:
        s.close()


if __name__ == "__main__":
    main()
