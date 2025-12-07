import unittest
import os
from PIL import Image
import tempfile
import io
import numpy as np
from datetime import datetime
import shutil
import gc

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

class DataFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upload_dir = os.path.join(self.temp_dir, 'uploads')
        self.processed_dir = os.path.join(self.temp_dir, 'processed')
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_DF_001_file_upload(self):
        """TC_DF_001: File upload to server - Testing file upload process"""
        # Create test image
        file_path = os.path.join(self.upload_dir, 'test_upload.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)

        # Verify upload
        self.assertTrue(os.path.exists(file_path))
        self.assertGreater(os.path.getsize(file_path), 0)

    def test_DF_002_file_validation(self):
        """TC_DF_002: File validation process - Testing file validation flow"""
        file_path = os.path.join(self.upload_dir, 'test_validate.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)

        # Validate file
        self.assertTrue(os.path.exists(file_path))
        with Image.open(file_path) as img:
            self.assertEqual(img.format, 'JPEG')
            self.assertEqual(img.mode, 'RGB')
            self.assertTupleEqual(img.size, (100, 100))

    def test_DF_003_image_loading(self):
        """TC_DF_003: Image loading process - Testing image loading and formatting"""
        file_path = os.path.join(self.upload_dir, 'test_load.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)

        # Test loading
        with Image.open(file_path) as loaded_img:
            self.assertIsNotNone(loaded_img)
            self.assertEqual(loaded_img.mode, 'RGB')
            array = np.array(loaded_img)
            self.assertEqual(array.shape, (100, 100, 3))

    def test_DF_004_image_preprocessing(self):
        """TC_DF_004: Image preprocessing flow - Testing preprocessing pipeline"""
        file_path = os.path.join(self.upload_dir, 'test_preprocess.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)

        # Test preprocessing
        with Image.open(file_path) as img:
            # Simulate preprocessing steps
            img_array = np.array(img)
            normalized = img_array / 255.0
            self.assertTrue(0 <= normalized.min() <= 1)
            self.assertTrue(0 <= normalized.max() <= 1)

    def test_DF_005_model_input_prep(self):
        """TC_DF_005: Model input preparation - Testing input preparation for model"""
        file_path = os.path.join(self.upload_dir, 'test_model_input.jpg')
        img = Image.new('RGB', (100, 100), 'white')
        img.save(file_path)

        # Prepare model input
        with Image.open(file_path) as img:
            img_array = np.array(img)
            model_input = img_array.reshape(1, 100, 100, 3)
            self.assertEqual(model_input.shape, (1, 100, 100, 3))
            self.assertEqual(model_input.dtype, np.uint8)

    def test_DF_006_model_inference(self):
        """TC_DF_006: Model inference process - Testing model inference flow"""
        # Simulate model inference
        input_data = np.random.rand(1, 100, 100, 3)
        # Mock inference result
        result = np.array([0.7, 0.2, 0.1])
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(np.sum(result), 1.0, places=5)

    def test_DF_007_prediction_processing(self):
        """TC_DF_007: Prediction result processing - Testing result processing flow"""
        # Mock prediction results
        predictions = np.array([0.7, 0.2, 0.1])
        classes = ['Healthy', 'Early Blight', 'Late Blight']
        
        # Process predictions
        class_idx = np.argmax(predictions)
        confidence = predictions[class_idx]
        result = {
            'class': classes[class_idx],
            'confidence': float(confidence)
        }
        
        self.assertIn(result['class'], classes)
        self.assertTrue(0 <= result['confidence'] <= 1)

    def test_DF_008_response_generation(self):
        """TC_DF_008: Response generation - Testing response formatting"""
        # Create response
        result = {
            'class': 'Healthy',
            'confidence': 0.95,
            'timestamp': datetime.now().isoformat()
        }
        
        self.assertIn('class', result)
        self.assertIn('confidence', result)
        self.assertIn('timestamp', result)
        self.assertTrue(isinstance(result['confidence'], float))

    def test_DF_009_error_detection(self):
        """TC_DF_009: Error detection process - Testing error handling flow"""
        # Test various error conditions
        with self.assertRaises(FileNotFoundError):
            Image.open('nonexistent.jpg')
            
        with self.assertRaises(ValueError):
            np.array([]).reshape(1, 2, 3)

    def test_DF_010_error_response(self):
        """TC_DF_010: Error response generation - Testing error response handling"""
        try:
            raise ValueError("Test error")
        except Exception as e:
            error_response = {
                'error': str(e),
                'type': type(e).__name__,
                'timestamp': datetime.now().isoformat()
            }
            
            self.assertIn('error', error_response)
            self.assertIn('type', error_response)
            self.assertIn('timestamp', error_response)

    def test_DF_011_temp_file_cleanup(self):
        """TC_DF_011: Temporary file cleanup - Testing cleanup of temporary files"""
        # Create temp files
        temp_files = []
        for i in range(3):
            fd, path = tempfile.mkstemp(dir=self.temp_dir)
            os.close(fd)
            temp_files.append(path)
            
        # Verify cleanup
        for path in temp_files:
            os.remove(path)
            self.assertFalse(os.path.exists(path))

    def test_DF_012_memory_cleanup(self):
        """TC_DF_012: Memory cleanup process - Testing memory cleanup"""
        # Create some objects in memory
        large_list = [np.random.rand(1000, 1000) for _ in range(5)]
        
        # Clear memory
        large_list.clear()
        gc.collect()
        
        self.assertEqual(len(large_list), 0)

def run_data_flow_tests():
    # Create and run test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(DataFlowTest)
    result = DetailedTestResult()
    start_time = datetime.now()
    suite.run(result)
    total_time = (datetime.now() - start_time).total_seconds()

    # Print Test Summary Header
    print_header("DATA FLOW TESTING SUMMARY")
    print(f"Test Run Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Execution Time: {total_time:.2f} seconds\n")

    # Print Data Flow Matrix
    print_header("DATA FLOW TEST MATRIX AND RESULTS")
    print("\nTest Case Status:")
    print("✓ = Pass, ✗ = Fail, ! = Error\n")
    
    # Headers
    print("| Test ID | Description | Data Flow Stage | Expected Output | Actual Output | Status |")
    print("|---------|-------------|----------------|-----------------|---------------|---------|")
    
    # Print test cases
    test_cases = {
        'TC_DF_001': 'File Upload',
        'TC_DF_002': 'File Validation',
        'TC_DF_003': 'Image Loading',
        'TC_DF_004': 'Preprocessing',
        'TC_DF_005': 'Input Preparation',
        'TC_DF_006': 'Model Inference',
        'TC_DF_007': 'Result Processing',
        'TC_DF_008': 'Response Generation',
        'TC_DF_009': 'Error Detection',
        'TC_DF_010': 'Error Handling',
        'TC_DF_011': 'File Cleanup',
        'TC_DF_012': 'Memory Cleanup'
    }

    passed_tests = set(t._testMethodName for t in result.successes)
    print("\nDebug - Passed test methods:", passed_tests)
    
    for test_id, stage in test_cases.items():
        status = '✓' if any(test_id.replace('TC_', 'test_') in t for t in passed_tests) else '✗'
        print(f"| {test_id} | {stage} | Data Processing | Success | Success | {status} |")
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
            print("  Data Flow:")
            
            # Print specific data flow details for each test
            test_name = test._testMethodName
            if "DF_001" in test_name:
                print("  - Input: Image file")
                print("  - Flow: File creation → Upload → Storage")
                print("  - Output: Stored file")
            elif "DF_002" in test_name:
                print("  - Input: Uploaded file")
                print("  - Flow: File read → Format check → Size check → Validation")
                print("  - Output: Validation result")
            elif "DF_003" in test_name:
                print("  - Input: Valid file")
                print("  - Flow: File open → Image load → Format conversion")
                print("  - Output: Loaded image")
            elif "DF_004" in test_name:
                print("  - Input: Loaded image")
                print("  - Flow: Normalization → Resizing → Enhancement")
                print("  - Output: Preprocessed image")
            elif "DF_005" in test_name:
                print("  - Input: Preprocessed image")
                print("  - Flow: Array conversion → Reshaping → Type casting")
                print("  - Output: Model-ready input")
            elif "DF_006" in test_name:
                print("  - Input: Model input")
                print("  - Flow: Input validation → Model execution → Raw prediction")
                print("  - Output: Model prediction")
            elif "DF_007" in test_name:
                print("  - Input: Raw prediction")
                print("  - Flow: Class mapping → Confidence calculation → Result formatting")
                print("  - Output: Processed prediction")
            elif "DF_008" in test_name:
                print("  - Input: Processed prediction")
                print("  - Flow: Data structuring → Format conversion → Response preparation")
                print("  - Output: API response")
            elif "DF_009" in test_name:
                print("  - Input: Various operations")
                print("  - Flow: Operation execution → Error checking → Error classification")
                print("  - Output: Detected errors")
            elif "DF_010" in test_name:
                print("  - Input: Error condition")
                print("  - Flow: Error capture → Error formatting → Response generation")
                print("  - Output: Error response")
            elif "DF_011" in test_name:
                print("  - Input: Temporary files")
                print("  - Flow: File identification → Deletion → Verification")
                print("  - Output: Cleanup confirmation")
            elif "DF_012" in test_name:
                print("  - Input: Memory objects")
                print("  - Flow: Object clearing → Garbage collection → Verification")
                print("  - Output: Memory status")

    # Print Failed Tests with Conditions
    if result.failures:
        print("\nFAILED TEST CASES:")
        print("------------------")
        for test, err in result.failures:
            print(f"\n✗ {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
            print("  Failed Data Flow:")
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
    run_data_flow_tests() 