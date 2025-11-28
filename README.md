# Інструкція з запуску
```sh
# Сторення віртуального серидовища
python -m venv .venv

# Linux/MacOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate.bat

# Встановлення модулів 
python -m pip install requirements.txt

# Запуск серверу
python run.py

# Запуск тестів
python -m unittest discover -s tests -v
```

# Лабораторна робота 2
Ієрархія проєкту
```text
flask_app_shevchuk/
|-- static/
|   |-- css/
|   |   |-- styles.css
|   |-- js/
|   |-- images/
|   |   |--  ...
|-- templates/
|   |-- componets/
|   |   |-- ...
|   |-- ...
|-- app.py
|-- requirements.txt
```

Код з файлу app.py
```python
from flask import Flask, render_template

app = Flask(__name__)

@app.get("/")
def resume():
    return render_template("resume.html", title="Резюме")

@app.get("/contacts")
def contacts():
    return render_template("contacts.html", title="Контакти")

if __name__ == "__main__":
    app.run(debug=True)
```

Робота сторінки резюме
![Скриншот сторінки резюме](lab_data/lab2/resume_screenshot.png "Скриншот сторінки резюме")

Робота форми з контактом
![Скриншот форми з контактом](lab_data/lab2/contact_screenshot.png "Скриншот форми з контактом")

# Лабораторна робота 3
## Частина 1

Змінена структура проєкту
```
├── app
│   ├── __init__.py
│   ├── static
│   │   ├── css
│   │   │   └── styles.css
│   │   └── images
│   │       └── logo.jpg
│   ├── templates
│   │   ├── base.html
│   │   ├── components
│   │   │   ├── footer.html
│   │   │   └── nav.html
│   │   ├── contacts.html
│   │   ├── home.html
│   │   └── resume.html
│   └── views.py
├── config.py
├── README.md
├── requirements.txt
└── run.py
```

Вивід безпомилокової роботи сервісу по переході на різні сторінки
![Flask Debug Output](lab_data/lab3/flask_debug_output1.png 'Flask Debug Output')

## Частина 2
Робота сторінки привітання з користувачем
![Users Page](lab_data/lab3/users_page_screenshot.png 'Users Page')
Робота сторінки з продуктом
![Products Page](lab_data/lab3/products_page_screenshot.png 'Products Page')

Тест сторінки з продуктом
```python
import unittest
from app import app

class FlaskAppTestCase(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_greeting_page(self):
        response = self.client.get('/products/IBM Vintage Think Pad?price=99999&in_stock=True&image=images/products/IBMThinkPad.jpg')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"IBM Vintage Think Pad", response.data)
        self.assertIn(b"99999", response.data)
        self.assertIn(b"True", response.data)
        self.assertIn(b"images/products/IBMThinkPad.jpg", response.data)

if __name__ == "__main__":
    unittest.main()
```

Успішне проходження тестів
![Test Screenshot](lab_data/lab3/tests_screenshot.png 'Test Screenshot')

# Лабораторна робота 4
Форма входу
![Login Form](lab_data/lab4/login_form_screenshot.png 'Login Form')

Сторінка профілю
![Profile page](lab_data/lab4/profile_with_working_coockies.png 'Profile page')

Робота з ключами
![Keys](lab_data/lab4/deleted_coockies.png 'Keys')

Зміна теми
![Theme switching](lab_data/lab4/dark_theme.png 'Theme switching')

# Лабораторна робота 5
Форма контактів
![Contacts Form](lab_data/lab5/contacts_form.png 'Contacts Form')

Форма контактів
![Login Form](lab_data/lab5/login_from.png 'Login Form')

Вивід логів
![Logs](lab_data/lab5/logs_screenshot.png 'Logs')

# Лабораторна робота 6
Додавання допису
![](lab_data/lab6/add_post.png)

Всі дописи
![](lab_data/lab6/all_posts.png)

Деталі допису
![](lab_data/lab6/post_details.png)

Зміна допису
![](lab_data/lab6/edit_post.png)

Видалення допису
![](lab_data/lab6/deleting_post.png)

Сторінка після видалення допису
![](lab_data/lab6/after_deletion.png)

Успішне проходження тестів
![](lab_data/lab6/tests.png)

# Лабораторна робота 7
Додавання продукту
![](lab_data/lab7/add_product.png)
Список продуктів
![](lab_data/lab7/product_list.png)
Огляд продукту
![](lab_data/lab7/product_view.png)
Щміна продукту
![](lab_data/lab7/product_edit.png)
Видалення продукту
![](lab_data/lab7/product_deletion.png)
Тести сторінки продуктів
![](lab_data/lab7/products_tests.png)