import unittest
import sys
from test_app import TestPotatoDiseaseClassification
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

def print_bva_summary():
    print_header("BOUNDARY VALUE ANALYSIS - DETAILED SUMMARY")
    
    # File Size Boundaries
    print("\n1. FILE SIZE BOUNDARIES")
    print("-" * 50)
    print("Minimum Boundary (1KB):")
    print("  - Just Below (TC_01): < 1KB [Expected: Reject]")
    print("  - At Boundary (TC_03): = 1KB [Expected: Accept]")
    print("  - Just Above: > 1KB [Expected: Accept]")
    
    print("\nMaximum Boundary (16MB):")
    print("  - Just Below: < 16MB [Expected: Accept]")
    print("  - At Boundary (TC_04): = 16MB [Expected: Accept]")
    print("  - Just Above (TC_02): > 16MB [Expected: Reject]")

    # Image Dimensions
    print("\n2. IMAGE DIMENSIONS")
    print("-" * 50)
    print("Minimum Dimensions (50x50):")
    print("  - Just Below (TC_05): 49x49 [Expected: Reject]")
    print("  - At Boundary (TC_06): 50x50 [Expected: Accept]")
    print("  - Just Above: 51x51 [Expected: Accept]")
    
    print("\nMaximum Dimensions (4096x4096):")
    print("  - Just Below: 4095x4095 [Expected: Accept]")
    print("  - At Boundary (TC_07): 4096x4096 [Expected: Accept]")
    print("  - Just Above: 4097x4097 [Expected: Reject]")

    # Aspect Ratio
    print("\n3. ASPECT RATIO")
    print("-" * 50)
    print("Valid Range (0.1 to 10):")
    print("  - Below Range (TC_09): < 0.1 [Expected: Reject]")
    print("  - Within Range: 1:1 [Expected: Accept]")
    print("  - Above Range: > 10 [Expected: Reject]")

    # Image Quality
    print("\n4. IMAGE QUALITY")
    print("-" * 50)
    print("Brightness Boundaries:")
    print("  - Too Dark (TC_10): < 20 [Expected: Reject]")
    print("  - Valid Range: 20-235 [Expected: Accept]")
    print("  - Too Bright (TC_11): > 235 [Expected: Reject]")

    print("\nColor Mode:")
    print("  - Invalid (TC_12): Grayscale [Expected: Reject]")
    print("  - Valid: RGB [Expected: Accept]")

    print("\nCompression Quality:")
    print("  - Too Compressed (TC_13): High artifacts [Expected: Reject]")
    print("  - Valid Compression: Normal quality [Expected: Accept]")
    print("  - Corrupted (TC_08): Data corruption [Expected: Reject]")

def run_tests():
    # Create and run test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPotatoDiseaseClassification)
    result = DetailedTestResult()
    start_time = datetime.now()
    suite.run(result)
    total_time = (datetime.now() - start_time).total_seconds()

    # Print BVA Summary first
    print_bva_summary()

    # Print Test Summary Header
    print_header("POTATO DISEASE CLASSIFICATION - TEST RESULTS")
    print(f"Test Run Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total Execution Time: {total_time:.2f} seconds\n")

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

    # Print Passed Tests
    if result.successes:
        print_header("PASSED TEST CASES")
        for test in result.successes:
            print(f"✓ {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
            print()

    # Print Failed Tests
    if result.failures:
        print_header("FAILED TEST CASES")
        for i, (test, err) in enumerate(result.failures, 1):
            print(f"\nFAILURE #{i}:")
            print(f"✗ {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
            print("  Error Details:")
            print("  " + str(err).replace('\n', '\n  '))
            print_separator('-')

    # Print Error Tests
    if result.errors:
        print_header("TEST ERRORS")
        for i, (test, err) in enumerate(result.errors, 1):
            print(f"\nERROR #{i}:")
            print(f"! {get_test_doc(test)}")
            print(f"  Time: {result.test_times[test]:.3f}s")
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
    run_tests() 