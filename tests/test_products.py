import unittest
import uuid
from app import create_app, db
from app.products.models import Product, Category
from app.users.models import User
from flask import get_flashed_messages


class ProductTestCase(unittest.TestCase):

    def setUp(self):
        """Налаштування перед кожним тестом"""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

            # Створюємо користувача
            unique_email = f"test_{uuid.uuid4().hex}@example.com"
            user = User(username='testuser', email=unique_email, password='password')
            db.session.add(user)
            db.session.commit()
            self.user_id = user.id

            # Створюємо категорію
            category = Category(name=f'Category_{uuid.uuid4().hex[:6]}')
            db.session.add(category)
            db.session.commit()
            self.category_id = category.id

    def tearDown(self):
        """Очищення після кожного тесту"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_product_success(self):
        """Тест успішного створення продукту"""
        with self.client:
            response = self.client.post('/products/create', data={
                'name': 'Test Product',
                'price': 10.5,
                'active': True,
                'category_id': self.category_id,
                'user_id': self.user_id
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            flashes = get_flashed_messages(with_categories=True)
            self.assertTrue(any(cat == 'success' and msg == 'Product added successfully!' for cat, msg in flashes))

        with self.app.app_context():
            product = Product.query.filter_by(name='Test Product').first()
            self.assertIsNotNone(product)
            self.assertEqual(product.price, 10.5)
            self.assertEqual(product.category_id, self.category_id)

    def test_update_product_success(self):
        """Тест успішного оновлення продукту"""
        with self.app.app_context():
            product = Product(name='Old Product', price=50, active=True,
                              category_id=self.category_id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        with self.client:
            response = self.client.post(f'/products/{product_id}/update', data={
                'name': 'Updated Product',
                'price': 75,
                'active': True,
                'category_id': self.category_id,
                'user_id': self.user_id
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)
            flashes = get_flashed_messages(with_categories=True)
            self.assertTrue(any(cat == 'success' and msg == 'Product updated successfully!' for cat, msg in flashes))

        with self.app.app_context():
            updated_product = Product.query.get(product_id)
            self.assertEqual(updated_product.name, 'Updated Product')
            self.assertEqual(updated_product.price, 75)

    def test_delete_product_success(self):
        """Тест успішного видалення продукту"""
        with self.app.app_context():
            product = Product(name='To Delete', price=30, active=True,
                              category_id=self.category_id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        with self.client:
            response = self.client.post(f'/products/{product_id}/delete', follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            flashes = get_flashed_messages(with_categories=True)
            self.assertTrue(any(cat == 'success' and msg == 'Product deleted successfully!' for cat, msg in flashes))

        with self.app.app_context():
            deleted_product = Product.query.get(product_id)
            self.assertIsNone(deleted_product)

    def test_products_list(self):
        """Тест відображення списку продуктів"""
        with self.app.app_context():
            p1 = Product(name='Product1', price=10, active=True, category_id=self.category_id)
            p2 = Product(name='Product2', price=20, active=True, category_id=self.category_id)
            p3 = Product(name='Inactive', price=30, active=False)
            db.session.add_all([p1, p2, p3])
            db.session.commit()

        response = self.client.get('/products/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Product1', response.data)
        self.assertIn(b'Product2', response.data)
        self.assertNotIn(b'Inactive', response.data)

    def test_detail_product(self):
        """Тест перегляду конкретного продукту"""
        with self.app.app_context():
            product = Product(name='Detail Product', price=99.99, active=True, category_id=self.category_id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        response = self.client.get(f'/products/{product_id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Detail Product', response.data)


if __name__ == '__main__':
    unittest.main()
