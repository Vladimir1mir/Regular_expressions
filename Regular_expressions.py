from pprint import pprint
import csv
import re
import os

# Исходные данные
raw_data = """lastname,firstname,surname,organization,position,phone,email
Усольцев Олег Валентинович,,,ФНС,главный специалист – эксперт отдела взаимодействия с федеральными органами власти Управления налогообложения имущества и доходов физических лиц,+7 (495) 913-04-78,opendata@nalog.ru
Мартиняхин Виталий Геннадьевич,,,ФНС,,+74959130037,
Наркаев,Вячеслав Рифхатович,,ФНС,,8 495-913-0168,
Мартиняхин,Виталий,Геннадьевич,ФНС,cоветник отдела Интернет проектов Управления информационных технологий,,
Лукина Ольга,,Владимировна,Минфин,,+7 (495) 983-36-99 доб. 2926,Olga.Lukina@minfin.ru
Паньшин Алексей Владимирович,,,Минфин,,8(495)748-49-73,1248@minfin.ru
Лагунцов Иван Алексеевич,,,Минфин,,+7 (495) 913-11-11 (доб. 0792),
Лагунцов Иван,,,,,,Ivan.Laguntcov@minfin.ru
Лукина,Оксана,Владимировна,Минфин,,+7 (495) 983-36-99 доб. 2929,OLukina@minfin.ru"""

# Создаем файл с исходными данными
with open("phonebook_raw.csv", "w", encoding="utf-8", newline='') as f:
    f.write(raw_data)

print("Файл phonebook_raw.csv создан с исходными данными")

# Читаем адресную книгу в формате CSV в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

print("Исходные данные:")
for i, row in enumerate(contacts_list):
    print(f"{i}: {row}")
print("\n" + "=" * 80 + "\n")

# Создаем словарь для хранения уникальных контактов
contacts_dict = {}

# Обрабатываем все строки, кроме заголовка
for contact in contacts_list[1:]:
    # Нормализация ФИО
    full_name_parts = " ".join(contact[:3]).split()

    # Заполняем ФИО (гарантируем 3 элемента)
    lastname = full_name_parts[0] if len(full_name_parts) > 0 else ""
    firstname = full_name_parts[1] if len(full_name_parts) > 1 else ""
    surname = full_name_parts[2] if len(full_name_parts) > 2 else ""

    # Нормализация телефона
    phone = contact[5] if len(contact) > 5 else ""
    normalized_phone = ""

    if phone and phone.strip():
        # Улучшенное регулярное выражение для обработки различных форматов телефонов
        phone_pattern = r'(\+7|8)?\s*\(?(\d{3,4})\)?[\s\-]?(\d{2,3})[\s\-]?(\d{2})[\s\-]?(\d{2})(\s*\(?(доб\.?)\s*(\d+)\)?)?'
        phone_match = re.search(phone_pattern, phone)

        if phone_match:
            # Формируем основной номер
            area_code = phone_match.group(2)
            # Если код города 4-значный (как 495), берем первые 3 цифры
            if len(area_code) == 4:
                area_code = area_code[1:]  # Берем последние 3 цифры из 495
            normalized_phone = f"+7({area_code}){phone_match.group(3)}-{phone_match.group(4)}-{phone_match.group(5)}"

            # Обрабатываем добавочный номер
            if phone_match.group(7):  # 'доб.' или 'доб'
                extension = phone_match.group(8)
                normalized_phone += f" доб.{extension}"

    # Безопасное получение остальных полей
    organization = contact[3] if len(contact) > 3 and contact[3] else ""
    position = contact[4] if len(contact) > 4 and contact[4] else ""
    email = contact[6] if len(contact) > 6 and contact[6] else ""

    # Создаем ключ для словаря на основе Фамилии и Имени
    key = (lastname.lower(), firstname.lower())

    # Объединение дубликатов
    if key in contacts_dict:
        existing_contact = contacts_dict[key]

        # Обновляем поля, если в новой записи они не пустые
        if not existing_contact[2] and surname:
            existing_contact[2] = surname
        if not existing_contact[3] and organization:
            existing_contact[3] = organization
        if not existing_contact[4] and position:
            existing_contact[4] = position
        if not existing_contact[5] and normalized_phone:
            existing_contact[5] = normalized_phone
        if not existing_contact[6] and email:
            existing_contact[6] = email
    else:
        new_contact = [
            lastname,
            firstname,
            surname,
            organization,
            position,
            normalized_phone,
            email
        ]
        contacts_dict[key] = new_contact

# Формируем итоговый список
result_list = [contacts_list[0]]  # Заголовок
result_list.extend(list(contacts_dict.values()))

# Сохраняем результат
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(result_list)

print("РЕЗУЛЬТАТ ОБРАБОТКИ:")
print("=" * 120)
for i, row in enumerate(result_list):
    print(f"{i}: {row}")

print(f"\nСтатистика:")
print(f"Исходных записей: {len(contacts_list) - 1}")
print(f"Уникальных записей после обработки: {len(contacts_dict)}")
print(f"Сохранено в файл: phonebook.csv")

# Анализ дубликатов
print(f"\nОбъединенные дубликаты:")
duplicates = {}
for contact in contacts_list[1:]:
    full_name_parts = " ".join(contact[:3]).split()
    if len(full_name_parts) >= 2:
        key = (full_name_parts[0].lower(), full_name_parts[1].lower())
        duplicates[key] = duplicates.get(key, 0) + 1

for key, count in duplicates.items():
    if count > 1:
        print(f"  {key[0]} {key[1]}: {count} записей объединены в одну")