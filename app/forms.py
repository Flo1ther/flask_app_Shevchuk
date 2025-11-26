from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, PasswordField, BooleanField, SelectField, DateTimeLocalField
from wtforms.validators import DataRequired, Email, Length, Regexp
from datetime import datetime, UTC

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


class PostForm(FlaskForm):
    title = StringField(
        'Title',
        validators=[
            DataRequired(message="Title is required"),
            Length(min=3, max=150, message="Title must be between 3 and 150 characters")
        ]
    )

    content = TextAreaField(
        'Content',
        validators=[
            DataRequired(message="Content is required"),
            Length(min=10, message="Content must be at least 10 characters long")
        ]
    )

    is_active = BooleanField('Visible', default=True)

    publish_date = DateTimeLocalField(
        'Publish Date',
        format='%Y-%m-%dT%H:%M',
        default=datetime.now(UTC),
        validators=[DataRequired(message="Publish date is required")]
    )

    category = SelectField(
        'Category',
        choices=[
            ('news', 'News'),
            ('publication', 'Publication'),
            ('tech', 'Tech'),
            ('other', 'Other')
        ],
        validators=[DataRequired(message="Category is required")]
    )

    submit = SubmitField('Submit')