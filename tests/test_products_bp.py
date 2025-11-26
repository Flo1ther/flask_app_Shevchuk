import unittest
from app import create_app

class FlaskAppTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_greeting_page(self):
        response = self.client.get('/products/IBM Vintage Think Pad?price=99999&in_stock=True&image=images/products/IBMThinkPad.jpg')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"IBM Vintage Think Pad", response.data)
        self.assertIn(b"99999", response.data)
        self.assertIn(b"True", response.data)
        self.assertIn(b"images/products/IBMThinkPad.jpg", response.data)

if __name__ == "__main__":
    unittest.main()