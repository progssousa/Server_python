import socket
import threading

HEADER = 64
PORT = 5050
SERVER = "0.0.0.0"
ADDR = (SERVER, PORT)
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = "!DISCONNECTED"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(ADDR)

clients = []
clients_lock = threading.Lock()

def broadcast(message, sender_conn):
    """Envia mensagem para todos os clientes exceto o remetente"""
    with clients_lock:
        for client in clients:
            if client != sender_conn:
                try:
                    client.send(message.encode(FORMAT))
                except:
                    pass

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    
    with clients_lock:
        clients.append(conn)
    
    # Pede o nickname do cliente
    conn.send("NICK".encode(FORMAT))
    nickname = conn.recv(1024).decode(FORMAT)
    
    join_message = f"[SERVER] {nickname} entrou no chat!"
    print(join_message)
    broadcast(join_message, conn)
    
    connected = True
    while connected:
        try:
            msg_length = conn.recv(HEADER).decode(FORMAT)
            if msg_length:
                msg_length = int(msg_length.strip())
                msg = conn.recv(msg_length).decode(FORMAT)
                
                if msg == DISCONNECT_MESSAGE:
                    connected = False
                    leave_message = f"[SERVER] {nickname} saiu do chat."
                    print(leave_message)
                    broadcast(leave_message, conn)
                else:
                    chat_message = f"[{nickname}] {msg}"
                    print(chat_message)
                    broadcast(chat_message, conn)
                    
        except Exception as e:
            print(f"[ERROR] {addr}: {e}")
            connected = False
    
    with clients_lock:
        clients.remove(conn)
    conn.close()

def start():
    server.listen()
    local_ip = socket.gethostbyname(socket.gethostname())
    print(f"[LISTENING] Server is listening on {local_ip}:{PORT}")
    print(f"[INFO] Chat server ready - accepting connections from any IP")
    
    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()
        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")

print("[STARTING] Chat server is starting...")
start()