from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, PasswordField, BooleanField, SelectField, DateTimeLocalField, SelectMultipleField
from wtforms.validators import DataRequired, Email, Length, Regexp, ValidationError, EqualTo
from datetime import datetime, UTC

from app.posts.models import Tag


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

class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=50)]
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6)]
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Register")

    def validate_username(self, username):
        from app.users.models import User
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("Username already exists")

    def validate_email(self, email):
        from app.users.models import User
        if User.query.filter_by(email=email.data).first():
            raise ValidationError("Email already exists")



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

    user_id = SelectField(
        'Author',
        coerce=int,
        validators=[DataRequired(message="Author is required")]
    )

    tags = SelectMultipleField(
        'Tags',
        coerce=int,
        validators=[DataRequired(message="Select at least one tag")]
    )

    submit = SubmitField('Submit')

    def set_author_choices(self):
        from app.users.models import User
        self.user_id.choices = [(u.id, u.username) for u in User.query.all()]

    def set_tag_choices(self):
        self.tags.choices = [(t.id, t.name) for t in Tag.query.all()]



class ProductForm(FlaskForm):
    name = StringField(
        'Product Name',
        validators=[
            DataRequired(message="Product name is required"),
            Length(min=2, max=100, message="Name must be between 2 and 100 characters")
        ]
    )

    price = StringField(
        'Price',
        validators=[
            DataRequired(message="Price is required")
        ]
    )

    active = BooleanField('Active', default=True)

    category_id = SelectField(
        'Category',
        coerce=int,
        validators=[DataRequired(message="Category is required")]
    )

    submit = SubmitField('Submit')

    def validate_price(self, field):
        try:
            price_value = float(field.data)
            if price_value < 0:
                raise ValidationError('Price must be a positive number')
        except ValueError:
            raise ValidationError('Price must be a valid number')