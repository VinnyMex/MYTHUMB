import unittest
import os
from thumbnail_creator.app.services import generate_thumbnail
from thumbnail_creator.app import create_app

class TestThumbnailGenerator(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['DATABASE_FILE'] = 'test.db'
        self.client = self.app.test_client()
        with self.app.app_context():
            from thumbnail_creator.app.database import init_db
            init_db()

        self.title = "Test Title"
        self.background_image_path = "thumbnail_creator/app/static/images/default_background.png"
        self.output_path = "test_thumbnail.png"

    def tearDown(self):
        if os.path.exists(self.output_path):
            os.remove(self.output_path)
        if os.path.exists('test.db'):
            os.remove('test.db')

    def test_generate_thumbnail(self):
        with self.app.app_context():
            result = generate_thumbnail(self.title, self.background_image_path, output_path=self.output_path)
            self.assertIsNotNone(result)
            self.assertTrue(os.path.exists(result))

if __name__ == '__main__':
    unittest.main()
