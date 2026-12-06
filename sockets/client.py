"""AutoPassport - TCP socket client.

Usage:
    python3 client.py <server_ip>                 # port 9000
    python3 client.py <server_ip> <port> [message]
"""
import socket
import sys

DEFAULT_PORT = 9000
BUFFER_SIZE = 1024
CONNECT_TIMEOUT = 5  # seconds; a firewall drop fails fast instead of hanging


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 client.py <server_ip> [port] [message]")
        return 2

    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PORT
    message = sys.argv[3] if len(sys.argv) > 3 else "Hello from AutoPassport client"

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(CONNECT_TIMEOUT)

    try:
        sock.connect((host, port))  # TCP 3-way handshake happens here
    except ConnectionRefusedError:
        print(f"[client] Connection refused: nothing is listening on {host}:{port}")
        sock.close()
        return 1
    except socket.timeout:
        print(f"[client] Timed out after {CONNECT_TIMEOUT}s connecting to {host}:{port} "
              "(firewall blocking, or wrong IP?)")
        sock.close()
        return 1
    except OSError as exc:
        print(f"[client] Could not connect to {host}:{port}: {exc}")
        sock.close()
        return 1

    try:
        my_ip, my_port = sock.getsockname()
        print(f"[client] Connected: {my_ip}:{my_port} -> {host}:{port}")

        sock.sendall(message.encode("utf-8"))
        print(f"[client] Sent: {message!r}")

        reply = sock.recv(BUFFER_SIZE).decode("utf-8", errors="replace")
        print(f"[client] Server replied: {reply}")

        sock.settimeout(None)
        input("[client] Connection is open - run 'ss -tnp | grep 9000' now. Press Enter to close...")
    except (OSError, EOFError) as exc:
        print(f"[client] Connection error: {exc}")
        return 1
    finally:
        sock.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())