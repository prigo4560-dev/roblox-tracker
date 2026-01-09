import requests
import time
import json
from datetime import datetime

# === НАСТРОЙКИ ===
USER_ID = "3759181248"  # ЗАМЕНИТЕ НА НУЖНЫЙ ID
CHECK_INTERVAL = 60  # Проверка каждые ... секунд (рекомендуется не менее 60)
LOG_FILE = "activity_log.txt"  # Файл для записи истории

# === API ССЫЛКИ ===
USER_API = f"https://users.roblox.com/v1/users/3759181248"
PRESENCE_API = "https://presence.roblox.com/v1/presence/users"

def get_username():
    """Узнает имя по ID"""
    try:
        response = requests.get(USER_API)
        return response.json().get("name", f"User_{USER_ID}")
    except:
        return f"User_{USER_ID}"

def check_status():
    """Проверяет текущий статус"""
    try:
        payload = {"userIds": [USER_ID]}
        response = requests.post(PRESENCE_API, json=payload)
        data = response.json()
        
        if not data.get("userPresences"):
            return "API_ERROR", None, None
            
        user = data["userPresences"][0]
        status_code = user.get("userPresenceType", 1)
        place_id = user.get("placeId")
        game_id = user.get("gameId")
        
        # Расшифровка кодов
        if status_code == 2:
            return "IN_GAME", place_id, game_id
        elif status_code == 3:
            return "IN_STUDIO", None, None
        else:
            return "OFFLINE", None, None
            
    except Exception as e:
        return f"ERROR: {e}", None, None

def log_event(event_text):
    """Записывает событие в файл и выводит на экран"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {event_text}"
    
    print(log_line)  # Показываем на экране
    
    # Пишем в файл
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_line + "\n")

# === ЗАПУСК ПРОГРАММЫ ===
if __name__ == "__main__":
    print("=" * 50)
    print(f"Запуск отслеживания. Пользователь: {get_username()}")
    print(f"Лог будет записываться в файл: {LOG_FILE}")
    print("Остановка: нажмите Ctrl+C")
    print("=" * 50)
    
    log_event(f"=== Начало отслеживания пользователя {USER_ID} ===")
    
    last_status = None
    
    try:
        while True:
            current_status, place_id, game_id = check_status()
            
            # Если статус изменился
            if current_status != last_status:
                if current_status == "IN_GAME":
                    log_event(f"В ИГРЕ | Place ID: {place_id} | Game ID: {game_id}")
                elif current_status == "IN_STUDIO":
                    log_event("В ROBLOX STUDIO")
                elif current_status == "OFFLINE":
                    log_event("НЕ В СЕТИ")
                else:
                    log_event(f"ОШИБКА: {current_status}")
                
                last_status = current_status
            
            time.sleep(CHECK_INTERVAL)
            
    except KeyboardInterrupt:
        log_event("=== Отслеживание остановлено пользователем ===")
        print("\nПрограмма остановлена. Данные сохранены в файл.")