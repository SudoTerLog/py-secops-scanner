import hashlib
import secrets
import string
passw = 'secret.txt'
# ask the admin to create a password
# просим админа создать пароль 
chars = input("Create a password: ")
# the hah variable hashes the entered password by the admin
# переменная hah хешированует  введенный пароль админом 
hah = hashlib.sha256(chars.encode()).hexdigest()
# open the file and write the password there
# открываем файл и записываем туда пароль
with open(passw, 'w', encoding='utf-8') as f:
    f.write(f"{hah} \n")
