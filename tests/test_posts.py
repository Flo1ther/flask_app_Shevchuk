import unittest
from datetime import datetime
from app import create_app, db
from app.posts.models import Post


class PostTestCase(unittest.TestCase):

    def setUp(self):
        """Налаштування перед кожним тестом"""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        """Очищення після кожного тесту"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_post_get(self):
        """Тест GET запиту на сторінку створення поста"""
        response = self.client.get('/users/post/create')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Title', response.data)
        self.assertIn(b'Content', response.data)

    def test_create_post_success(self):
        """Тест успішного створення поста"""
        with self.client:
            response = self.client.post('/users/post/create', data={
                'title': 'Test Post',
                'content': 'This is test content for the post.',
                'is_active': True,
                'publish_date': datetime.now().strftime('%Y-%m-%dT%H:%M'),
                'category': 'tech'
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Post added successfully!', flashes.get('success', ''))

        # Перевіряємо, що пост додано до БД
        with self.app.app_context():
            post = Post.query.filter_by(title='Test Post').first()
            self.assertIsNotNone(post)
            self.assertEqual(post.content, 'This is test content for the post.')
            self.assertEqual(post.category, 'tech')

    def test_create_post_validation_error(self):
        """Тест валідації при створенні поста"""
        response = self.client.post('/users/post/create', data={
            'title': 'T',  # Занадто короткий title
            'content': 'Short',  # Занадто короткий content
            'category': 'tech'
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Title must be between 3 and 150 characters', response.data)

    def test_posts_list(self):
        """Тест відображення списку постів"""
        # Додаємо тестові пости
        with self.app.app_context():
            post1 = Post(title='First Post', content='Content 1', category='news', is_active=True)
            post2 = Post(title='Second Post', content='Content 2', category='tech', is_active=True)
            post3 = Post(title='Hidden Post', content='Content 3', category='other', is_active=False)
            db.session.add_all([post1, post2, post3])
            db.session.commit()

        response = self.client.get('/users/post')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'First Post', response.data)
        self.assertIn(b'Second Post', response.data)
        self.assertNotIn(b'Hidden Post', response.data)  # Прихований пост не має відображатися

    def test_detail_post(self):
        """Тест перегляду конкретного поста"""
        with self.app.app_context():
            post = Post(title='Detail Post', content='Detailed content', category='publication', is_active=True)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f'/users/post/{post_id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Detail Post', response.data)
        self.assertIn(b'Detailed content', response.data)

    def test_detail_post_not_found(self):
        """Тест перегляду неіснуючого поста"""
        response = self.client.get('/users/post/9999')
        self.assertEqual(response.status_code, 404)

    def test_update_post_get(self):
        """Тест GET запиту на сторінку редагування поста"""
        with self.app.app_context():
            post = Post(title='Update Post', content='Content to update', category='tech', is_active=True)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f'/users/post/{post_id}/update')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Update Post', response.data)
        self.assertIn(b'Content to update', response.data)

    def test_update_post_success(self):
        """Тест успішного оновлення поста"""
        with self.app.app_context():
            post = Post(title='Old Title', content='Old content', category='news', is_active=True)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        with self.client:
            response = self.client.post(f'/users/post/{post_id}/update', data={
                'title': 'New Title',
                'content': 'Updated content for the post.',
                'is_active': True,
                'publish_date': datetime.now().strftime('%Y-%m-%dT%H:%M'),
                'category': 'tech'
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Post updated successfully!', flashes.get('success', ''))

        # Перевіряємо, що пост оновлено в БД
        with self.app.app_context():
            updated_post = Post.query.get(post_id)
            self.assertEqual(updated_post.title, 'New Title')
            self.assertEqual(updated_post.content, 'Updated content for the post.')
            self.assertEqual(updated_post.category, 'tech')

    def test_delete_post_get(self):
        """Тест GET запиту на сторінку підтвердження видалення"""
        with self.app.app_context():
            post = Post(title='Delete Post', content='Content to delete', category='other', is_active=True)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f'/users/post/{post_id}/delete')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Delete Post', response.data)

    def test_delete_post_success(self):
        """Тест успішного видалення поста"""
        with self.app.app_context():
            post = Post(title='To Delete', content='This will be deleted', category='news', is_active=True)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        with self.client:
            response = self.client.post(f'/users/post/{post_id}/delete', follow_redirects=True)
            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Post deleted successfully!', flashes.get('success', ''))

        # Перевіряємо, що пост видалено з БД
        with self.app.app_context():
            deleted_post = Post.query.get(post_id)
            self.assertIsNone(deleted_post)


if __name__ == '__main__':
    unittest.main()