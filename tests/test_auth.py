import unittest
from railway_x import create_app
from railway_x.models import db, User

class TestAuthAndModels(unittest.TestCase):
    def setUp(self):
        # Configure app to run in testing/sqlite-in-memory mode
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation_and_hashing(self):
        # Create user
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpassword123')
        db.session.add(user)
        db.session.commit()
        
        # Query user
        queried = User.query.filter_by(username='testuser').first()
        self.assertIsNotNone(queried)
        self.assertTrue(queried.check_password('testpassword123'))
        self.assertFalse(queried.check_password('wrongpassword'))
        self.assertFalse(queried.is_verified)
        self.assertFalse(queried.is_admin)

    def test_admin_seeding(self):
        # Test seeded database admin from package initializer
        from railway_x import seed_data
        seed_data()
        
        admin = User.query.filter_by(username='admin').first()
        self.assertIsNotNone(admin)
        self.assertTrue(admin.is_admin)
        self.assertTrue(admin.is_verified)
        self.assertTrue(admin.check_password('admin123'))

if __name__ == '__main__':
    unittest.main()
