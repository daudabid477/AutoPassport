"""AutoPassport - TCP socket server: who is connecting?

Usage:
    python3 server.py 127.0.0.1    # loopback only     (Tests 1 and 2)
    python3 server.py 0.0.0.0      # every interface   (Tests 3 and 4)
    python3 server.py <host> <port>
"""
import socket
import sys

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9000
BUFFER_SIZE = 1024


def classify(conn: socket.socket, client_ip: str) -> tuple[str, str]:
    """LOCAL if the client is 127.0.0.1 or the server's own IP, else REMOTE.

    conn.getsockname() is the server-side end of THIS connection, so even when
    the listening socket is bound to 0.0.0.0 it gives the exact IP the client
    reached (127.0.0.1 in Test 1, the LAN IP in Tests 3 and 4).
    """
    server_ip = conn.getsockname()[0]
    verdict = "LOCAL" if client_ip in ("127.0.0.1", server_ip) else "REMOTE"
    return verdict, server_ip


def handle(conn: socket.socket, addr: tuple[str, int], port: int) -> None:
    client_ip, client_port = addr
    verdict, server_ip = classify(conn, client_ip)

    print(f"[server] Accepted connection from {client_ip}:{client_port}")
    print(f"[server] TCP 4-tuple: client {client_ip}:{client_port} <-> server {server_ip}:{port}")

    data = conn.recv(BUFFER_SIZE)
    print(f"[server] Received: {data.decode('utf-8', errors='replace')!r}")

    conn.sendall(verdict.encode("utf-8"))
    print(f"[server] Replied: {verdict}")

    # Keep the connection open until the client closes it, so `ss -tnp`
    # shows both ends as ESTAB while the client waits for Enter.
    while conn.recv(BUFFER_SIZE):
        pass
    print(f"[server] Client {client_ip}:{client_port} closed the connection\n")


def main() -> None:
    host = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HOST
    port = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PORT

    # Listening socket: only waits for new connections.
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Allow an immediate restart between tests (no "Address already in use").
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(5)
    print(f"[server] Listening on {host}:{port}  (Ctrl+C to stop)")

    try:
        while True:
            # accept() returns a NEW connected socket for this one client.
            conn, addr = server.accept()
            with conn:
                try:
                    handle(conn, addr, port)
                except OSError as exc:  # e.g. client reset the connection
                    print(f"[server] Connection error with {addr[0]}:{addr[1]}: {exc}\n")
    except KeyboardInterrupt:
        print("\n[server] Shutting down")
    finally:
        server.close()


if __name__ == "__main__":
    main()