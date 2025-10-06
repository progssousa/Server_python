import socket
import threading

HEADER = 64
PORT = 5050
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = "!DISCONNECTED"

SERVER = input("Digite o IP do servidor (ou Enter para localhost): ").strip()
if not SERVER:
    SERVER = "127.0.0.1"

ADDR = (SERVER, PORT)

try:
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(ADDR)
    print(f"[CONNECTED] Successfully connected to {SERVER}:{PORT}")
except Exception as e:
    print(f"[ERROR] Could not connect to server: {e}")
    exit()

nickname = input("Escolha seu nickname: ")

def receive():
    """Thread para receber mensagens do servidor"""
    while True:
        try:
            message = client.recv(2048).decode(FORMAT)
            
            if message == "NICK":
                client.send(nickname.encode(FORMAT))
            else:
                print(message)
        except:
            print("[ERROR] Conexão perdida com o servidor.")
            client.close()
            break

def send(msg):
    try:
        message = msg.encode(FORMAT)
        msg_length = len(message)
        send_length = str(msg_length).encode(FORMAT)
        send_length += b' ' * (HEADER - len(send_length))
        client.send(send_length)
        client.send(message)
    except Exception as e:
        print(f"[ERROR] Failed to send message: {e}")

print("\n=== Chat Client ===")
print("Você entrou no chat!")
print("Digite 'quit' para sair")
print("===================\n")

# Inicia thread para receber mensagens
receive_thread = threading.Thread(target=receive)
receive_thread.daemon = True
receive_thread.start()

while True:
    msg = input("")
    
    if msg.lower() == 'quit':
        send(DISCONNECT_MESSAGE)
        print("[DISCONNECTED] Você saiu do chat.")
        break
    
    if msg.strip():
        send(msg)

client.close()