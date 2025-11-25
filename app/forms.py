from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, PasswordField, BooleanField, SelectField
from wtforms.validators import DataRequired, Email, Length, Regexp

class ContactForm(FlaskForm):
    name = StringField("Ім’я", validators=[DataRequired(), Length(min=4, max=10, message="Ім’я повинно містити від 4 до 10 символів.")])
    email = StringField("Email", validators=[DataRequired(), Email(message="Невірний формат email.")])
    phone = StringField("Phone", validators=[Regexp(r"^\+380\d{9}$", message="Телефон повинен бути у форматі +380XXXXXXXXX")])
    subject = SelectField( "Тема",
        choices=[
            ("support", "Підтримка"),
            ("business", "Бізнес запит"),
            ("other", "Інше")
        ],
        validators=[DataRequired()]
    )
    message = TextAreaField("Повідомлення", validators=[DataRequired(), Length(min=10)])
    submit = SubmitField("Надіслати")


class LoginForm(FlaskForm):
    username = StringField("Username / Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Запам’ятати мене")
    submit = SubmitField("Увійти")