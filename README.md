# Лабораторна робота 2
Ієрархія проєкту
```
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
