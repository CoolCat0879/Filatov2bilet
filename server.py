import socket
import threading
import os
from datetime import datetime

HOST = '127.0.0.1'
PORT = 12345
MAX_CLIENTS = 5

client_semaphore = threading.Semaphore(MAX_CLIENTS)

file_lock = threading.Lock()

id_counters = {}

def get_file_path(ip: str) -> str:
    return f"{ip}.txt"

def get_next_id(ip: str) -> int:
    file_path = get_file_path(ip)
    if ip not in id_counters:
        if os.path.exists(file_path):
            last_id = 0
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            last_id = int(line.split(':', 1)[0])
                        except ValueError:
                            pass
            id_counters[ip] = last_id
        else:
            id_counters[ip] = 0
    id_counters[ip] += 1
    return id_counters[ip]

def handle_client(conn: socket.socket, addr):
    ip = addr[0]
    print(f"[+] Подключен клиент: {ip}:{addr[1]}")
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            message = data.decode('utf-8')

            if message.startswith("WRITE|"):
                payload = message.split("|", 1)[1].strip()
                parts = payload.split()
                if len(parts) < 4:
                    conn.sendall("Ошибка: введите Фамилия Имя Отчество Возраст через пробел.".encode('utf-8'))
                    continue

                age = parts[-1]
                fio = " ".join(parts[:-1])

                with file_lock:
                    file_path = get_file_path(ip)
                    current_id = get_next_id(ip)
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    # Формат: id: ФИО, Возраст, IP, время
                    record = f"{current_id}: {fio}, {age}, {ip}, {timestamp}\n"
                    with open(file_path, 'a', encoding='utf-8') as f:
                        f.write(record)

                conn.sendall(f"Данные записаны. ID={current_id}".encode('utf-8'))

            elif message == "READ":
                with file_lock:
                    file_path = get_file_path(ip)
                    if os.path.exists(file_path):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                    else:
                        content = "Файл еще не создан. Сначала выполните запись данных."
                conn.sendall(content.encode('utf-8'))

            else:
                conn.sendall("Неизвестная команда.".encode('utf-8'))

    except Exception as e:
        print(f"[!] Ошибка с клиентом {ip}: {e}")
    finally:
        conn.close()
        print(f"[-] Клиент отключен: {ip}")

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(MAX_CLIENTS)
    print(f"[*] Сервер запущен на {HOST}:{PORT}. Максимум клиентов: {MAX_CLIENTS}")

    while True:
        conn, addr = server.accept()
        client_semaphore.acquire()
        thread = threading.Thread(target=handle_client_wrapper, args=(conn, addr))
        thread.daemon = True
        thread.start()

def handle_client_wrapper(conn, addr):
    try:
        handle_client(conn, addr)
    finally:
        client_semaphore.release()

if __name__ == "__main__":
    start_server()