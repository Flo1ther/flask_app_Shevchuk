from flask import render_template, request, redirect, url_for, flash, session
from . import posts_bp
from .models import Post
from app.forms import PostForm
from app.models import db


@posts_bp.route('/post')
def posts():
    """Відображення списку всіх видимих постів за датою публікації (спадання)"""
    all_posts = Post.query.filter_by(is_active=True).order_by(Post.posted.desc()).all()
    return render_template('posts.html', posts=all_posts)


@posts_bp.route('/post/create', methods=['GET', 'POST'])
def create_post():
    """Створення нового поста"""
    form = PostForm()

    if form.validate_on_submit():
        # Отримуємо автора з сесії або встановлюємо 'Anonymous'
        author = session.get('username', 'Anonymous')

        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data,
            category=form.category.data,
            author=author
        )

        db.session.add(new_post)
        db.session.commit()

        flash('Post added successfully!', 'success')
        return redirect(url_for('posts.posts'))

    return render_template('add_post.html', form=form, title='Create Post')


@posts_bp.route('/post/<int:id>')
def detail_post(id):
    """Перегляд конкретного поста"""
    post = Post.query.get_or_404(id)
    return render_template('detail_post.html', post=post)


@posts_bp.route('/post/<int:id>/update', methods=['GET', 'POST'])
def update_post(id):
    """Редагування поста"""
    post = Post.query.get_or_404(id)
    form = PostForm(obj=post)

    if request.method == 'GET':
        # Вручну ініціалізуємо publish_date, оскільки назва атрибута в моделі інша (posted)
        form.publish_date.data = post.posted

    if form.validate_on_submit():
        form.populate_obj(post)
        # Вручну оновлюємо posted, оскільки populate_obj не зробить це автоматично
        post.posted = form.publish_date.data

        db.session.commit()

        flash('Post updated successfully!', 'success')
        return redirect(url_for('posts.detail_post', id=post.id))

    return render_template('add_post.html', form=form, title='Edit Post', post=post)


@posts_bp.route('/post/<int:id>/delete', methods=['GET', 'POST'])
def delete_post(id):
    """Видалення поста"""
    post = Post.query.get_or_404(id)

    if request.method == 'POST':
        db.session.delete(post)
        db.session.commit()

        flash('Post deleted successfully!', 'success')
        return redirect(url_for('posts.posts'))

    # GET запит - показуємо сторінку підтвердження
    return render_template('delete_confirm.html', post=post)