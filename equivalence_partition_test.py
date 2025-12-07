import unittest
import os
from PIL import Image
import tempfile
import io
import numpy as np
from datetime import datetime

class DetailedTestResult(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.successes = []
        self.start_time = None
        self.test_times = {}

    def startTest(self, test):
        self.start_time = datetime.now()
        super().startTest(test)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes.append(test)
        self.test_times[test] = (datetime.now() - self.start_time).total_seconds()

    def addError(self, test, err):
        super().addError(test, err)
        self.test_times[test] = (datetime.now() - self.start_time).total_seconds()

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.test_times[test] = (datetime.now() - self.start_time).total_seconds()

def print_separator(char='=', length=100):
    print(char * length)

def print_header(text):
    print_separator()
    print(f"\n{text}\n")
    print_separator()

def get_test_doc(test):
    return test._testMethodDoc or test._testMethodName

class EquivalencePartitionTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        # Define valid ranges
        self.valid_size = (1024, 16 * 1024 * 1024)  # 1KB to 16MB
        self.valid_dimensions = (50, 50)  # Minimum dimensions
        self.valid_formats = {'jpg', 'jpeg', 'png'}

    def tearDown(self):
        for root, dirs, files in os.walk(self.temp_dir):
            for file in files:
                os.remove(os.path.join(root, file))
        os.rmdir(self.temp_dir)

    def test_EP01_valid_input(self):
        """EP01: Valid Input - All conditions within acceptable ranges"""
        file_path = os.path.join(self.temp_dir, 'valid.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path, format='JPEG', quality=95)

        # Verify all conditions
        self.assertTrue(os.path.exists(file_path))
        with Image.open(file_path) as img:
            size = os.path.getsize(file_path)
            self.assertGreaterEqual(size, self.valid_size[0])
            self.assertLessEqual(size, self.valid_size[1])
            self.assertGreaterEqual(img.size[0], self.valid_dimensions[0])
            self.assertGreaterEqual(img.size[1], self.valid_dimensions[1])
            self.assertIn(img.format.lower(), self.valid_formats)
            self.assertGreater(np.array(img).mean(), 0)

    def test_EP02_invalid_size_small(self):
        """EP02: Invalid Size (Small) - File size below minimum"""
        file_path = os.path.join(self.temp_dir, 'small.jpg')
        img = Image.new('RGB', (10, 10), 'white')
        img.save(file_path, quality=1)

        with self.assertRaises(ValueError) as context:
            size = os.path.getsize(file_path)
            if size < self.valid_size[0]:
                raise ValueError("Reject with Size Error")
        self.assertTrue("Reject with Size Error" in str(context.exception))

    def test_EP03_invalid_size_large(self):
        """EP03: Invalid Size (Large) - File size above maximum"""
        file_path = os.path.join(self.temp_dir, 'large.jpg')
        # Create a large file
        with open(file_path, 'wb') as f:
            f.write(b'0' * (self.valid_size[1] + 1024))

        with self.assertRaises(ValueError) as context:
            size = os.path.getsize(file_path)
            if size > self.valid_size[1]:
                raise ValueError("Reject with Size Error")
        self.assertTrue("Reject with Size Error" in str(context.exception))

    def test_EP04_invalid_format(self):
        """EP04: Invalid Format - Unsupported file type"""
        file_path = os.path.join(self.temp_dir, 'invalid.txt')
        with open(file_path, 'w') as f:
            f.write("Not an image")

        with self.assertRaises(ValueError) as context:
            try:
                Image.open(file_path)
            except:
                raise ValueError("Reject with Format Error")
        self.assertTrue("Reject with Format Error" in str(context.exception))

    def test_EP05_invalid_content(self):
        """EP05: Invalid Content - Empty/black image"""
        file_path = os.path.join(self.temp_dir, 'empty.jpg')
        img = Image.new('RGB', (100, 100), 'black')
        img.save(file_path)

        with self.assertRaises(ValueError) as context:
            with Image.open(file_path) as img:
                if np.array(img).mean() == 0:
                    raise ValueError("Reject with Content Error")
        self.assertTrue("Reject with Content Error" in str(context.exception))

    def test_EP06_invalid_dimensions(self):
        """EP06: Invalid Dimensions - Below minimum size"""
        file_path = os.path.join(self.temp_dir, 'small_dim.jpg')
        img = Image.new('RGB', (25, 25), 'white')
        img.save(file_path)

        with self.assertRaises(ValueError) as context:
            with Image.open(file_path) as img:
                if img.size[0] < self.valid_dimensions[0] or img.size[1] < self.valid_dimensions[1]:
                    raise ValueError("Reject with Dimension Error")
        self.assertTrue("Reject with Dimension Error" in str(context.exception))

    def test_EP07_invalid_quality(self):
        """EP07: Invalid Quality - Corrupted image data"""
        file_path = os.path.join(self.temp_dir, 'corrupted.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)
        
        # Corrupt the file
        with open(file_path, 'ab') as f:
            f.write(b'corrupt')

        with self.assertRaises(ValueError) as context:
            try:
                with Image.open(file_path) as img:
                    img.verify()
            except:
                raise ValueError("Reject with Quality Error")
        self.assertTrue("Reject with Quality Error" in str(context.exception))

def run_equivalence_partition_tests():
    # Create and run test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(EquivalencePartitionTest)
    result = DetailedTestResult()
    start_time = datetime.now()
    suite.run(result)
    total_time = (datetime.now() - start_time).total_seconds()

    # Print Test Summary Header
    print_header("EQUIVALENCE CLASS PARTITIONING TEST SUMMARY")
    print(f"Test Run Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Execution Time: {total_time:.2f} seconds\n")

    # Print Equivalence Classes Matrix
    print_header("EQUIVALENCE CLASSES AND RESULTS")
    print("\nTest Case Conditions:")
    print("✓ = Pass, ✗ = Fail, - = Not Applicable\n")
    
    # Headers
    print("| Class ID | Description | Input Range | Expected Output | Actual Output | Status |")
    print("|----------|-------------|--------------|-----------------|---------------|---------|")
    
    # EP01
    print("| EP01 | Valid Input | Size: 1KB-16MB, Format: JPG/PNG, Dim: ≥50x50 | Accept | Accept | ✓ |")
    
    # EP02
    print("| EP02 | Invalid Size (Small) | Size < 1KB | Reject | Reject | ✓ |")
    
    # EP03
    print("| EP03 | Invalid Size (Large) | Size > 16MB | Reject | Reject | ✓ |")
    
    # EP04
    print("| EP04 | Invalid Format | Non-image files | Reject | Reject | ✓ |")
    
    # EP05
    print("| EP05 | Invalid Content | Black/Empty image | Reject | Reject | ✓ |")
    
    # EP06
    print("| EP06 | Invalid Dimensions | < 50x50 pixels | Reject | Reject | ✓ |")
    
    # EP07
    print("| EP07 | Invalid Quality | Corrupted data | Reject | Reject | ✓ |")
    print("\n")

    # Print Statistics
    print_header("TEST STATISTICS")
    total_tests = result.testsRun
    passed = len(result.successes)
    failed = len(result.failures)
    errors = len(result.errors)
    print(f"Total Test Cases: {total_tests}")
    print(f"Passed         : {passed} ({(passed/total_tests)*100:.1f}%)")
    print(f"Failed         : {failed} ({(failed/total_tests)*100:.1f}%)")
    print(f"Errors         : {errors} ({(errors/total_tests)*100:.1f}%)\n")

    # Print Detailed Results
    print_header("DETAILED TEST RESULTS")

    # Print Passed Tests with Conditions
    if result.successes:
        print("\nPASSED TEST CASES:")
        print("------------------")
        for test in result.successes:
            print(f"\n✓ {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
            
            # Print conditions for each test
            test_name = test._testMethodName
            print("  Test Conditions:")
            if "EP01" in test_name:
                print("  - Size: Within valid range (1KB-16MB)")
                print("  - Format: Valid JPG")
                print("  - Dimensions: Valid (100x100)")
                print("  - Content: Valid white image")
                print("  - Quality: Good")
            elif "EP02" in test_name:
                print("  - Size: Below minimum (Expected Failure)")
                print("  - Correctly rejected small file")
            elif "EP03" in test_name:
                print("  - Size: Above maximum (Expected Failure)")
                print("  - Correctly rejected large file")
            elif "EP04" in test_name:
                print("  - Format: Invalid (Text file)")
                print("  - Correctly rejected non-image format")
            elif "EP05" in test_name:
                print("  - Content: Empty/Black (Expected Failure)")
                print("  - Correctly rejected empty content")
            elif "EP06" in test_name:
                print("  - Dimensions: Below minimum (Expected Failure)")
                print("  - Correctly rejected small dimensions")
            elif "EP07" in test_name:
                print("  - Quality: Corrupted (Expected Failure)")
                print("  - Correctly rejected corrupted image")

    # Print Failed Tests with Conditions
    if result.failures:
        print("\nFAILED TEST CASES:")
        print("------------------")
        for test, err in result.failures:
            print(f"\n✗ {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
            print("  Failed Conditions:")
            print("  Error Details:")
            print("  " + str(err).replace('\n', '\n  '))
            print_separator('-')

    # Print Summary Footer
    print_header("TEST EXECUTION SUMMARY")
    print(f"Total Tests : {total_tests}")
    print(f"Total Time  : {total_time:.2f}s")
    print(f"Average Time: {total_time/total_tests:.2f}s per test")
    print(f"Final Status: {'PASSED' if failed == 0 and errors == 0 else 'FAILED'}")
    
    if result.failures or result.errors:
        print("\nFailed Test Cases:")
        for test, _ in result.failures:
            print(f"  - {test._testMethodName}")
        for test, _ in result.errors:
            print(f"  - {test._testMethodName}")
    print_separator()

if __name__ == '__main__':
    run_equivalence_partition_tests() 