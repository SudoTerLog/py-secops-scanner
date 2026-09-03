import subprocess
import socket
import sqlite3
from datetime import datetime
import os
import glob
import hashlib
import time
import getpass
# open the file in which the password hash is stored
# открываем файл, в котором хранится хеш пароля
with open ('secret.txt', 'r', encoding='utf-8') as f:
    saved_hash = f.read().strip()
# ask the admin to enter a password
# просим админа ввести пароль 
passwrd = input("Enter your password to start scanning: ")
# we hash the entered password by the admin for verification
# хешируем введеный пароль админом для проверки 
input_hash = hashlib.sha256(passwrd.encode()).hexdigest()
# compare the hashes, if they match then we start scanning the networks, if not the program stops working
# сравниваем хеширы если совпадают то начинаем сканировать сети если нет программа перестаёт работать
if input_hash == saved_hash:
    print("[+] Access is allowed. Starting network scan...")
else:
    print("[-] Error! Invalid password. Access blocked.")
    exit()
currect_date_time =  datetime.now().strftime("%Y-%m-%d %H:%M:%S")#  превращаем дату и время в текстовую строку
                                                                    # turn date and time into a text string
conn = sqlite3.connect('network_log.db')# создали переменную и создаем подключение к файлу базы
                                        # created a variable and created a connection to the database file
cursor = conn.cursor()# # Создаем курсор для выполнения SQL-запросов # Creating a cursor for executing SQL queries
cursor.execute("""
CREATE TABLE IF NOT EXISTS scan_results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT UNIQUE,
    hostname TEXT,
    status TEXT,
    scan_date TEXT
)
""") # SQL-запрос для создания таблицы # SQL-query to create a table
# Basic part of the IP address for network scanning
# Базовая часть IP-адреса для сканирования сети
target_ip = "192.168.0."
# create a variable thanks to which we will count and display the number of online addresses
# создаем переменную благодаря которой будем считать и выводить количество онлайн адрессов 
online_ip = 0
# create a variable thanks to which we will count and display the number of offline addresses
# создаем переменную благодаря которой будем считать и выводить количество офлайн адрессов
offline_ip = 0
# search cycle
# цикл перебора 
for i in range(1, 11):
    # connect ip with the numbers obtained from the search
    # соединяем ip с полученными числами из перебора
    current_ip = f"{target_ip}{i}"
    print(f"DEBUG: We are checking the address now -> {current_ip}")
# By default, stdout=subprocess.PIPE returns data as a byte string (bytes).
# To automatically decode them into plain text (str), specify encoding='cp866'.
# По умолчанию stdout=subprocess.PIPE возвращает данные в виде байтовой строки (bytes).
# Чтобы автоматически декодировать их в обычный текст (str), указываем кодировку encoding='cp866'.
    result = subprocess.run(['ping', '-n', '1', current_ip],
                     stdout=subprocess.PIPE,
                     encoding='cp866',
                     )
# If the return code is 0, the node is accessible (if block), otherwise it is inaccessible (else block)
# Если код возврата равен 0, узел доступен (блок if), иначе — недоступен (блок else)
    if  result.returncode == 0:
        try:
            online_ip += 1
            name_info = socket.gethostbyaddr(curect_ip)
            cursor.execute("INSERT OR REPLACE INTO scan_results (ip, hostname, status, scan_date) VALUES (?, ?, ?, ?)",
                           (current_ip, name_info[0], 'ONLINE', currect_date_time))
            print(f"[+] This i:len({current_ip}) is ONLINE | name: {name_info}")
        except:
            print(f"[+] ip:{current_ip} - name: aildri")
    else:
        offline_ip += 1
        cursor.execute("INSERT OR REPLACE INTO scan_results (ip, hostname, status, scan_date) VALUES (?, ?, ?, ?)",
        (current_ip, 'Unknown', 'OFFLINE', currect_date_time))
        print(f"[-] This i:{current_ip} is OFFLINE | name:...")
conn.commit() # сохраняем SQL базу/saving the SQL database
# We form the backup name using the [:10] slice to get only the date (YYYY-MM-DD)
# Формируем имя бэкапа, используя срез [:10] для получения только даты (ГГГГ-ММ-ДД)
backup_name = f"dump_{currect_date_time[:10]}.sql"
# open the backup for writing and make a text dump while the database is open
# открываем бэкап для записи и делаем текстовый дамп пока база открыта 
with open(backup_name, 'w', encoding='utf-8') as f:
    for line in conn.iterdump(): #
        f.write(f"{line} \n")
print(f"[+] Backup successfully created: {backup_name}")
conn.close()# закрывает SQL базу/closes the SQL database
# find all text dump files in the folder
# находим все файлы текстовых дампов в папке
backups = glob.glob("dump_*.sql")
# calculate the number of seconds in 7 days
# вычисляем количество секунд в 7 днях 
seven_days_in_second = 7*24*60*60
# let's go through each backup file found
# перебераем каждый найденный файл бэкапа
for backups_file in backups :
    # get the file modification time in seconds
    # получаем время изменения файла в секундах
    file_age_seconds = os.path.getmtime(backups_file)
    # count how many seconds ago it was changed
    # считаем сколько секунд назад он был изменен
    how_old_seconds = time.time() - file_age_seconds
    # compare the old backup with days
    # сравниваем старый бэкап с днями 
    if how_old_seconds > seven_days_in_second:
        # if more than 7 days we delete
        # если больше 7 дней удаляем 
        os.remove(backups_file)
        print(f"[-] Old backup deleted: {backups_file}")
        # if not more we leave
        # если не больше оставляем 
    else:
        print(f" Backup {backups_file} still fresh, leave it.")
    
print("Scanning complete....")
print(f"Number of ONLINE IP addresses: {online_ip}")
print(f"Number of OFFLINE IP addresses: {offline_ip}")