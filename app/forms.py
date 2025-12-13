from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    SubmitField,
    PasswordField,
    BooleanField,
    SelectField,
    DateTimeLocalField,
    SelectMultipleField
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    Regexp,
    ValidationError,
    EqualTo
)
from flask_wtf.file import FileField, FileAllowed
from datetime import datetime, UTC

from app.posts.models import Tag


class ContactForm(FlaskForm):
    name = StringField(
        "Ім’я",
        validators=[DataRequired(), Length(min=4, max=10)]
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )
    phone = StringField(
        "Phone",
        validators=[Regexp(r"^\+380\d{9}$")]
    )
    subject = SelectField(
        "Тема",
        choices=[
            ("support", "Підтримка"),
            ("business", "Бізнес запит"),
            ("other", "Інше")
        ],
        validators=[DataRequired()]
    )
    message = TextAreaField(
        "Повідомлення",
        validators=[DataRequired(), Length(min=10)]
    )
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


class UpdateAccountForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=50)]
    )

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )

    about_me = TextAreaField(
        "About me",
        validators=[Length(max=140)]
    )

    image = FileField(
        "Update Profile Picture",
        validators=[FileAllowed(["jpg", "jpeg", "png"])]
    )

    submit = SubmitField("Update profile")

    def validate_email(self, email):
        from flask_login import current_user
        from app.users.models import User

        if email.data != current_user.email:
            if User.query.filter_by(email=email.data).first():
                raise ValidationError("Email already exists")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField(
        "Current Password",
        validators=[DataRequired()]
    )

    new_password = PasswordField(
        "New Password",
        validators=[DataRequired(), Length(min=6)]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("new_password")]
    )

    submit = SubmitField("Change Password")


class PostForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[DataRequired(), Length(min=3, max=150)]
    )
    content = TextAreaField(
        "Content",
        validators=[DataRequired(), Length(min=10)]
    )
    is_active = BooleanField("Visible", default=True)

    publish_date = DateTimeLocalField(
        "Publish Date",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now(UTC),
        validators=[DataRequired()]
    )

    category = SelectField(
        "Category",
        choices=[
            ("news", "News"),
            ("publication", "Publication"),
            ("tech", "Tech"),
            ("other", "Other")
        ],
        validators=[DataRequired()]
    )

    user_id = SelectField(
        "Author",
        coerce=int,
        validators=[DataRequired()]
    )

    tags = SelectMultipleField(
        "Tags",
        coerce=int,
        validators=[DataRequired()]
    )

    submit = SubmitField("Submit")

    def set_author_choices(self):
        from app.users.models import User
        self.user_id.choices = [(u.id, u.username) for u in User.query.all()]

    def set_tag_choices(self):
        self.tags.choices = [(t.id, t.name) for t in Tag.query.all()]


class ProductForm(FlaskForm):
    name = StringField(
        "Product Name",
        validators=[DataRequired(), Length(min=2, max=100)]
    )
    price = StringField("Price", validators=[DataRequired()])
    active = BooleanField("Active", default=True)
    category_id = SelectField(
        "Category",
        coerce=int,
        validators=[DataRequired()]
    )
    submit = SubmitField("Submit")

    def validate_price(self, field):
        try:
            price = float(field.data)
            if price < 0:
                raise ValidationError("Price must be positive")
        except ValueError:
            raise ValidationError("Price must be a number")
