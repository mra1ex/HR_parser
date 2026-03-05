import requests
import pandas as pd
import time
from bs4 import BeautifulSoup

all_vacancies = []

urls = [
    'https://api.hh.ru/vacancies?per_page=100&page=0&ored_clusters=true&area=1&area=2019&area=2&area=2088&search_field=name&search_field=company_name&search_field=description&enable_snippets=false&industry=8.484&L_save_area=true&text=Инженер-конструктор&experience=between1And3&experience=noExperience&search_session_id=48be0cfb-c134-4944-a989-b5e8903e5b33',
    'https://api.hh.ru/vacancies?per_page=100&page=1&ored_clusters=true&area=1&area=2019&area=2&area=2088&search_field=name&search_field=company_name&search_field=description&enable_snippets=false&industry=8.484&L_save_area=true&text=Инженер-конструктор&experience=between1And3&experience=noExperience&search_session_id=48be0cfb-c134-4944-a989-b5e8903e5b33'
]


headers = {'User-Agent': 'Mozilla/5.0'}

for url in urls:
    try:
        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            vacancy_ids = [item.get('id') for item in items]
            all_vacancies.extend(vacancy_ids)
            print(f"Добавлено {len(items)} вакансий из запроса.")
        else:
            print(f"Сервер вернул ошибку {response.status_code}")

        time.sleep(1)

    except requests.exceptions.RequestException as e:
        print(f"Произошла ошибка соединения: {e}")

print(f"\nШаг 2: Найдено {len(all_vacancies)} вакансий. Начинаю детальную обработку...")
full_details = []

for i, v_id in enumerate(all_vacancies, 1):
    detail_url = f"https://api.hh.ru/vacancies/{v_id}"

    try:
        res = requests.get(detail_url, headers=headers, timeout=10)
        if res.status_code == 200:
            v = res.json()

            raw_html = v.get('description', '')
            if raw_html:
                clean_description = BeautifulSoup(raw_html, "html.parser").get_text(separator='\n').strip().replace('\n', '')

            else:
                clean_description = "Описание отсутствует"

            full_details.append({
                'Название': v.get('name'),
                'Компания': v.get('employer', {}).get('name'),
                'Описание': clean_description,
            })

            if i % 10 == 0 or i == len(all_vacancies):
                print(f"Обработано {i} из {len(all_vacancies)}...")

        else:
            print(f"Вакансия {v_id}: ошибка {res.status_code}")

        time.sleep(0.25)

    except Exception as e:
        print(f"Ошибка на ID {v_id}: {e}")


if full_details:
    df = pd.DataFrame(full_details)
    filename = "vacancies_full_report.xlsx"
    df.to_excel(filename, index=False)
    print(f"\n--- ГОТОВО ---")
    print(f"Все данные сохранены в файл: {filename}")
else:
    print("Данные не были собраны.")