import unittest
from app import create_app, db
from app.products.models import Product, Category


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
            # Створюємо тестові категорії
            category1 = Category(name='Electronics')
            category2 = Category(name='Books')
            db.session.add_all([category1, category2])
            db.session.commit()

    def tearDown(self):
        """Очищення після кожного тесту"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_product_get(self):
        """Тест GET запиту на сторінку створення продукту"""
        response = self.client.get('/products/create')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Product Name', response.data)
        self.assertIn(b'Price', response.data)

    def test_create_product_success(self):
        """Тест успішного створення продукту"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            category_id = category.id

        with self.client:
            response = self.client.post('/products/create', data={
                'name': 'Test Product',
                'price': '99.99',
                'active': True,
                'category_id': category_id
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Product added successfully!', flashes.get('success', ''))

        # Перевіряємо, що продукт додано до БД
        with self.app.app_context():
            product = Product.query.filter_by(name='Test Product').first()
            self.assertIsNotNone(product)
            self.assertEqual(product.price, 99.99)
            self.assertEqual(product.category_id, category_id)
            self.assertTrue(product.active)

    def test_create_product_validation_error(self):
        """Тест валідації при створенні продукту"""
        response = self.client.post('/products/create', data={
            'name': 'T',  # Занадто короткий name
            'price': 'invalid',  # Невалідна ціна
            'category_id': 1
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Name must be between 2 and 100 characters', response.data)

    def test_products_list(self):
        """Тест відображення списку продуктів"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product1 = Product(name='Laptop', price=999.99, active=True, category_id=category.id)
            product2 = Product(name='Mouse', price=25.50, active=True, category_id=category.id)
            product3 = Product(name='Hidden Product', price=50.00, active=False, category_id=category.id)
            db.session.add_all([product1, product2, product3])
            db.session.commit()

        response = self.client.get('/products/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Laptop', response.data)
        self.assertIn(b'Mouse', response.data)
        self.assertNotIn(b'Hidden Product', response.data)  # Неактивний продукт не має відображатися

    def test_detail_product(self):
        """Тест перегляду конкретного продукту"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Books').first()
            product = Product(name='Python Book', price=45.99, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        response = self.client.get(f'/products/{product_id}')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Python Book', response.data)
        self.assertIn(b'45.99', response.data)

    def test_detail_product_not_found(self):
        """Тест перегляду неіснуючого продукту"""
        response = self.client.get('/products/9999')
        self.assertEqual(response.status_code, 404)

    def test_update_product_get(self):
        """Тест GET запиту на сторінку редагування продукту"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product = Product(name='Old Product', price=100.00, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        response = self.client.get(f'/products/{product_id}/update')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Old Product', response.data)

    def test_update_product_success(self):
        """Тест успішного оновлення продукту"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product = Product(name='Old Product', price=50.00, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id
            new_category = Category.query.filter_by(name='Books').first()
            new_category_id = new_category.id

        with self.client:
            response = self.client.post(f'/products/{product_id}/update', data={
                'name': 'New Name',
                'price': '75.50',
                'active': False,
                'category_id': new_category_id
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Product updated successfully!', flashes.get('success', ''))

        # Перевіряємо, що продукт оновлено в БД
        with self.app.app_context():
            updated_product = Product.query.get(product_id)
            self.assertEqual(updated_product.name, 'New Name')
            self.assertEqual(updated_product.price, 75.50)
            self.assertTrue(updated_product.active)
            self.assertEqual(updated_product.category_id, new_category_id)

        with self.client:
            response = self.client.post(f'/products/{product_id}/update', data={
                'name': 'Product Without Category',
                'price': '50.00',
                'active': True,
                'category_id': 0  # 0 означає "No Category"
            }, follow_redirects=True)

            self.assertEqual(response.status_code, 200)

        # Перевіряємо, що категорія видалена
        #with self.app.app_context():
        #    updated_product = Product.query.get(product_id)
        #    self.assertIsNone(updated_product.category_id)

    def test_delete_product_get(self):
        """Тест GET запиту на сторінку підтвердження видалення"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product = Product(name='Delete Product', price=30.00, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        response = self.client.get(f'/products/{product_id}/delete')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Delete Product', response.data)

    def test_delete_product_success(self):
        """Тест успішного видалення продукту"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product = Product(name='To Delete', price=20.00, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        with self.client:
            response = self.client.post(f'/products/{product_id}/delete', follow_redirects=True)
            self.assertEqual(response.status_code, 200)

            # Перевіряємо flash повідомлення через session
            with self.client.session_transaction() as sess:
                flashes = dict(sess.get('_flashes', []))
                self.assertIn('Product deleted successfully!', flashes.get('success', ''))

        # Перевіряємо, що продукт видалено з БД
        with self.app.app_context():
            deleted_product = Product.query.get(product_id)
            self.assertIsNone(deleted_product)

    def test_product_created_at_not_visible(self):
        """Тест що created_at не відображається користувачу"""
        with self.app.app_context():
            category = Category.query.filter_by(name='Electronics').first()
            product = Product(name='Test Product', price=99.99, active=True, category_id=category.id)
            db.session.add(product)
            db.session.commit()
            product_id = product.id

        # Перевіряємо сторінку деталей
        response = self.client.get(f'/products/{product_id}')
        self.assertNotIn(b'created_at', response.data.lower())
        self.assertNotIn(b'Created At', response.data)

        # Перевіряємо список продуктів
        response = self.client.get('/products/')
        self.assertNotIn(b'created_at', response.data.lower())


if __name__ == '__main__':
    unittest.main()