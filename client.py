import socket

HOST = '127.0.0.1'
PORT = 12345

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    print(f"[*] Подключено к серверу {HOST}:{PORT}")

    while True:
        print("\n--- МЕНЮ ---")
        print("1. Запись данных")
        print("2. Чтение данных")
        print("3. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == '1':
            print("Введите данные (Фамилия Имя Отчество Возраст через пробел):")
            user_input = input("> ").strip()

            parts = user_input.split()
            if len(parts) < 4:
                print("Ошибка: нужно ввести Фамилия Имя Отчество Возраст.")
                continue

            age = parts[-1]
            if not age.isdigit():
                print("Ошибка: возраст должен быть числом.")
                continue

            message = f"WRITE|{user_input}"
            client.sendall(message.encode('utf-8'))
            response = client.recv(4096).decode('utf-8')
            print(f"[Сервер]: {response}")

        elif choice == '2':
            client.sendall("READ".encode('utf-8'))
            response = client.recv(65536).decode('utf-8')
            print("\n--- Данные из файла ---")
            print(response)
            print("-----------------------")

        elif choice == '3':
            print("Выход...")
            break

        else:
            print("Неверный выбор.")

    client.close()

if __name__ == "__main__":
    main()