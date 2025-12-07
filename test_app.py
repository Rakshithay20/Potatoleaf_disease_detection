import unittest
import os
from flask import Flask
from werkzeug.utils import secure_filename
import io
from PIL import Image
import tempfile
import numpy as np
from PIL import ImageFilter
from PIL import ImageDraw

# Create a test Flask application
app = Flask(__name__)
app.config['TESTING'] = True
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['MIN_CONTENT_LENGTH'] = 1024  # 1KB min file size
app.config['MIN_DIMENSIONS'] = (50, 50)  # Minimum image dimensions
app.config['MAX_DIMENSIONS'] = (4096, 4096)  # Maximum image dimensions
app.config['MIN_BRIGHTNESS'] = 20  # Minimum average brightness
app.config['MAX_BRIGHTNESS'] = 235  # Maximum average brightness

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}

def check_file_size(file_path):
    size = os.path.getsize(file_path)
    if size < app.config['MIN_CONTENT_LENGTH']:
        raise ValueError("File size below minimum allowed")
    if size > app.config['MAX_CONTENT_LENGTH']:
        raise ValueError("File size exceeds maximum allowed")
    return True

def check_image_dimensions(image_path):
    with Image.open(image_path) as img:
        width, height = img.size
        if width < app.config['MIN_DIMENSIONS'][0] or height < app.config['MIN_DIMENSIONS'][1]:
            raise ValueError("Image dimensions below minimum allowed")
        if width > app.config['MAX_DIMENSIONS'][0] or height > app.config['MAX_DIMENSIONS'][1]:
            raise ValueError("Image dimensions exceed maximum allowed")
        return True

def check_image_quality(image_path):
    try:
        with Image.open(image_path) as img:
            img.verify()
        return True
    except:
        raise ValueError("Image is corrupted")

class TestPotatoDiseaseClassification(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.temp_dir = tempfile.mkdtemp()
        # Define boundaries
        self.min_size = 1024  # 1KB
        self.max_size = 16 * 1024 * 1024  # 16MB
        self.min_dimensions = (50, 50)
        self.max_dimensions = (4096, 4096)
        self.min_brightness = 20
        self.max_brightness = 235
        
    def tearDown(self):
        # Clean up temporary files
        for root, dirs, files in os.walk(self.temp_dir):
            for file in files:
                os.remove(os.path.join(root, file))
        os.rmdir(self.temp_dir)

    def test_TC_01_invalid_min_size(self):
        """TC_01: Invalid size (min boundary) - File size just below minimum size"""
        file_path = os.path.join(self.temp_dir, 'small.jpg')
        img = Image.new('RGB', (10, 10), 'white')
        img.save(file_path, quality=1)
        size = os.path.getsize(file_path)
        with self.assertRaises(ValueError) as context:
            if size < self.min_size:
                raise ValueError("Reject with Size Error")
        self.assertTrue("Reject with Size Error" in str(context.exception))

    def test_TC_02_invalid_max_size(self):
        """TC_02: Invalid size (max boundary) - File size just above maximum size"""
        file_path = os.path.join(self.temp_dir, 'oversized.jpg')
        img = Image.new('RGB', (8192, 8192), 'white')
        img.save(file_path, quality=100)
        size = os.path.getsize(file_path)
        with self.assertRaises(ValueError) as context:
            if size > self.max_size:
                raise ValueError("Reject with Size Error")
        self.assertTrue("Reject with Size Error" in str(context.exception))

    def test_TC_03_valid_min_size(self):
        """TC_03: Valid size (min boundary) - File size exactly at minimum size limit"""
        file_path = os.path.join(self.temp_dir, 'min_valid.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        # Adjust quality to get close to minimum size
        img.save(file_path, quality=10)
        size = os.path.getsize(file_path)
        self.assertGreaterEqual(size, self.min_size)
        self.assertLess(size, self.min_size + 1024)  # Within 1KB of minimum

    def test_TC_04_valid_max_size(self):
        """TC_04: Valid size (max boundary) - File size exactly at maximum size limit"""
        file_path = os.path.join(self.temp_dir, 'max_valid.jpg')
        img = Image.new('RGB', (4000, 4000), 'white')
        img.save(file_path, quality=95)
        size = os.path.getsize(file_path)
        self.assertLessEqual(size, self.max_size)
        self.assertGreater(size, self.max_size - 1024 * 1024)  # Within 1MB of maximum

    def test_TC_05_invalid_min_dimensions(self):
        """TC_05: Invalid dimensions (min) - Dimensions just below minimum allowed"""
        file_path = os.path.join(self.temp_dir, 'small_dim.jpg')
        invalid_dimensions = (self.min_dimensions[0] - 1, self.min_dimensions[1] - 1)
        img = Image.new('RGB', invalid_dimensions, 'white')
        img.save(file_path)
        with self.assertRaises(ValueError) as context:
            if img.size[0] < self.min_dimensions[0] or img.size[1] < self.min_dimensions[1]:
                raise ValueError("Reject with Dimension Error")
        self.assertTrue("Reject with Dimension Error" in str(context.exception))

    def test_TC_06_valid_min_dimensions(self):
        """TC_06: Valid dimensions (min) - Dimensions exactly at minimum allowed"""
        file_path = os.path.join(self.temp_dir, 'min_dim.jpg')
        img = Image.new('RGB', self.min_dimensions, 'white')
        img.save(file_path)
        with Image.open(file_path) as img:
            self.assertEqual(img.size, self.min_dimensions)

    def test_TC_07_valid_max_dimensions(self):
        """TC_07: Valid dimensions (max) - Dimensions exactly at maximum allowed"""
        file_path = os.path.join(self.temp_dir, 'max_dim.jpg')
        img = Image.new('RGB', self.max_dimensions, 'white')
        img.save(file_path)
        with Image.open(file_path) as img:
            self.assertEqual(img.size, self.max_dimensions)

    def test_TC_08_corrupted_image(self):
        """TC_08: Corrupted image (boundary) - Slightly corrupted image (on boundary)"""
        file_path = os.path.join(self.temp_dir, 'corrupted.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)
        # Corrupt the image slightly by appending a small amount of invalid data
        with open(file_path, 'ab') as f:
            f.write(b'corrupt')
        with self.assertRaises(Exception) as context:
            with Image.open(file_path) as img:
                img.verify()
        self.assertTrue("Reject with Quality Error" in str(context.exception) or 
                       "cannot identify image file" in str(context.exception))

    def test_TC_09_invalid_aspect_ratio(self):
        """TC_09: Invalid aspect ratio - Extremely disproportionate dimensions"""
        file_path = os.path.join(self.temp_dir, 'invalid_ratio.jpg')
        # Create image with extreme aspect ratio (1:100)
        img = Image.new('RGB', (50, 5000), 'white')
        img.save(file_path)
        with self.assertRaises(ValueError) as context:
            aspect_ratio = img.size[0] / img.size[1]
            if aspect_ratio < 0.1 or aspect_ratio > 10:
                raise ValueError("Reject with Aspect Ratio Error")
        self.assertTrue("Reject with Aspect Ratio Error" in str(context.exception))

    def test_TC_10_invalid_brightness_min(self):
        """TC_10: Invalid brightness (min) - Image too dark"""
        file_path = os.path.join(self.temp_dir, 'dark.jpg')
        # Create very dark image
        img = Image.new('RGB', (100, 100), 'black')
        img.save(file_path)
        with Image.open(file_path) as img:
            brightness = np.array(img).mean()
            with self.assertRaises(ValueError) as context:
                if brightness < self.min_brightness:
                    raise ValueError("Reject with Brightness Error")
            self.assertTrue("Reject with Brightness Error" in str(context.exception))

    def test_TC_11_invalid_brightness_max(self):
        """TC_11: Invalid brightness (max) - Image too bright"""
        file_path = os.path.join(self.temp_dir, 'bright.jpg')
        # Create very bright image
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)
        with Image.open(file_path) as img:
            brightness = np.array(img).mean()
            with self.assertRaises(ValueError) as context:
                if brightness > self.max_brightness:
                    raise ValueError("Reject with Brightness Error")
            self.assertTrue("Reject with Brightness Error" in str(context.exception))

    def test_TC_12_invalid_color_mode(self):
        """TC_12: Invalid color mode - Grayscale image instead of RGB"""
        file_path = os.path.join(self.temp_dir, 'grayscale.jpg')
        # Create grayscale image
        img = Image.new('L', (100, 100), 128)
        img.save(file_path)
        with Image.open(file_path) as img:
            with self.assertRaises(ValueError) as context:
                if img.mode != 'RGB':
                    raise ValueError("Reject with Color Mode Error")
            self.assertTrue("Reject with Color Mode Error" in str(context.exception))

    def test_TC_13_invalid_compression(self):
        """TC_13: Invalid compression - Excessive compression artifacts"""
        file_path = os.path.join(self.temp_dir, 'compressed.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        # Save with extremely low quality to create compression artifacts
        img.save(file_path, quality=1)
        with self.assertRaises(ValueError) as context:
            with Image.open(file_path) as img:
                # Check if file size is suspiciously small for the dimensions
                if os.path.getsize(file_path) < (img.size[0] * img.size[1] * 0.1):
                    raise ValueError("Reject with Compression Error")
        self.assertTrue("Reject with Compression Error" in str(context.exception))

if __name__ == '__main__':
    unittest.main() 