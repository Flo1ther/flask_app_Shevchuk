import unittest
import uuid
from datetime import datetime
from app import create_app, db
from app.posts.models import Post, Tag
from app.users.models import User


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

            # Унікальний користувач
            unique_id = uuid.uuid4().hex
            user = User(
                username=f'testuser_{unique_id[:8]}',  # унікальний username
                email=f'test_{unique_id}@example.com',  # унікальний email
                password='password'
            )
            db.session.add(user)
            db.session.commit()
            self.user_id = user.id

            # Унікальний тег
            tag = Tag(name=f'TestTag_{unique_id[:6]}')
            db.session.add(tag)
            db.session.commit()
            self.tag_id = tag.id

    def tearDown(self):
        """Очищення після кожного тесту"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_post_get(self):
        response = self.client.get('/users/post/create')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Title', response.data)
        self.assertIn(b'Content', response.data)

    def test_create_post_success(self):
        with self.client:
            response = self.client.post('/users/post/create', data={
                'title': 'Test Post',
                'content': 'This is test content for the post.',
                'is_active': True,
                'publish_date': datetime.now().strftime('%Y-%m-%dT%H:%M'),
                'category': 'tech',
                'user_id': self.user_id,
                'tags': [self.tag_id]
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Post added successfully!', response.data)

        with self.app.app_context():
            post = Post.query.filter_by(title='Test Post').first()
            self.assertIsNotNone(post)
            self.assertEqual(post.content, 'This is test content for the post.')
            self.assertEqual(post.category, 'tech')
            self.assertEqual(len(post.tags), 1)

    def test_create_post_validation_error(self):
        response = self.client.post('/users/post/create', data={
            'title': 'T',
            'content': 'Short',
            'category': 'tech',
            'user_id': self.user_id,
            'tags': [self.tag_id]
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Title must be between 3 and 150 characters', response.data)

    def test_posts_list(self):
        with self.app.app_context():
            post1 = Post(title='First Post', content='Content 1', category='news', is_active=True, user_id=self.user_id)
            post2 = Post(title='Second Post', content='Content 2', category='tech', is_active=True, user_id=self.user_id)
            post3 = Post(title='Hidden Post', content='Content 3', category='other', is_active=False, user_id=self.user_id)
            db.session.add_all([post1, post2, post3])
            db.session.commit()

        response = self.client.get('/users/post')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'First Post', response.data)
        self.assertIn(b'Second Post', response.data)
        self.assertNotIn(b'Hidden Post', response.data)

    def test_detail_post(self):
        with self.app.app_context():
            post = Post(title='Detail Post', content='Detailed content', category='publication', is_active=True, user_id=self.user_id)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f'/users/post/{post_id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Detail Post', response.data)
        self.assertIn(b'Detailed content', response.data)

    def test_detail_post_not_found(self):
        response = self.client.get('/users/post/9999')
        self.assertEqual(response.status_code, 404)

    def test_update_post_success(self):
        with self.app.app_context():
            post = Post(title='Old Title', content='Old content', category='news', is_active=True, user_id=self.user_id)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.post(f'/users/post/{post_id}/update', data={
            'title': 'New Title',
            'content': 'Updated content for the post.',
            'is_active': True,
            'publish_date': datetime.now().strftime('%Y-%m-%dT%H:%M'),
            'category': 'tech',
            'user_id': self.user_id,
            'tags': [self.tag_id]
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Post updated successfully!', response.data)

        with self.app.app_context():
            updated_post = Post.query.get(post_id)
            self.assertEqual(updated_post.title, 'New Title')
            self.assertEqual(updated_post.content, 'Updated content for the post.')
            self.assertEqual(len(updated_post.tags), 1)

    def test_delete_post_success(self):
        with self.app.app_context():
            post = Post(title='To Delete', content='This will be deleted', category='news', is_active=True, user_id=self.user_id)
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.post(f'/users/post/{post_id}/delete', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Post deleted successfully!', response.data)

        with self.app.app_context():
            deleted_post = Post.query.get(post_id)
            self.assertIsNone(deleted_post)

    def test_post_with_tags(self):
        response = self.client.post('/users/post/create', data={
            'title': 'Tagged Post',
            'content': 'Content with tags',
            'category': 'news',
            'user_id': self.user_id,
            'tags': [self.tag_id],
            'is_active': True,
            'publish_date': datetime.now().strftime('%Y-%m-%dT%H:%M')
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Post added successfully!', response.data)

        with self.app.app_context():
            post = Post.query.filter_by(title='Tagged Post').first()
            self.assertIsNotNone(post)
            self.assertEqual(len(post.tags), 1)


if __name__ == '__main__':
    unittest.main()
