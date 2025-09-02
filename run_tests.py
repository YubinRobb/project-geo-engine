#!/usr/bin/env python3
"""
Comprehensive test runner for Imprintly platform
Runs unit tests, integration tests, and end-to-end tests
"""

import os
import sys
import subprocess
import argparse
import time
from pathlib import Path
from typing import List, Dict, Any

class ImprintlyTestRunner:
    """Test runner for the Imprintly platform"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.test_results = {
            "unit": {"passed": 0, "failed": 0, "skipped": 0},
            "integration": {"passed": 0, "failed": 0, "skipped": 0},
            "e2e": {"passed": 0, "failed": 0, "skipped": 0},
            "ai_worker": {"passed": 0, "failed": 0, "skipped": 0}
        }
        
    def setup_environment(self):
        """Setup test environment"""
        print("🔧 Setting up test environment...")
        
        # Set test environment variables
        test_env = {
            "PYTHON_ENV": "test",
            "NODE_ENV": "test",
            "LOG_LEVEL": "WARNING",
            "TEST_DATABASE_URL": "sqlite:///test_imprintly.db",
            "TEST_API_BASE_URL": "http://localhost:8000",
            "DEEPSEEK_API_KEY": "test_key",
            "SUPABASE_URL": "https://test.supabase.co",
            "SUPABASE_SERVICE_KEY": "test_service_key",
            "AWS_ACCESS_KEY_ID": "test_aws_key",
            "AWS_SECRET_ACCESS_KEY": "test_aws_secret",
            "SQS_QUEUE_URL": "https://sqs.us-east-1.amazonaws.com/123456789/test-queue",
            "SECRET_KEY": "test_secret_key_for_jwt_signing_in_tests_only"
        }
        
        for key, value in test_env.items():
            os.environ[key] = value
        
        print("✅ Test environment configured")
    
    def run_command(self, command: List[str], description: str, cwd: str = None) -> bool:
        """Run a command and return success status"""
        print(f"🏃 {description}...")
        
        try:
            result = subprocess.run(
                command,
                cwd=cwd or self.project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                print(f"✅ {description} completed successfully")
                return True
            else:
                print(f"❌ {description} failed:")
                print(f"STDOUT: {result.stdout}")
                print(f"STDERR: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"⏰ {description} timed out")
            return False
        except Exception as e:
            print(f"❌ {description} failed with exception: {e}")
            return False
    
    def run_unit_tests(self) -> bool:
        """Run unit tests"""
        print("\n" + "="*60)
        print("🧪 Running Unit Tests")
        print("="*60)
        
        # Backend unit tests
        backend_success = self.run_command(
            ["python", "-m", "pytest", "tests/unit/backend/", "-v", "--tb=short"],
            "Backend unit tests"
        )
        
        # AI Worker unit tests
        ai_worker_success = self.run_command(
            ["python", "-m", "pytest", "tests/unit/ai_worker/", "-v", "--tb=short"],
            "AI Worker unit tests"
        )
        
        return backend_success and ai_worker_success
    
    def run_integration_tests(self) -> bool:
        """Run integration tests"""
        print("\n" + "="*60)
        print("🔗 Running Integration Tests")
        print("="*60)
        
        return self.run_command(
            ["python", "-m", "pytest", "tests/integration/", "-v", "--tb=short", "-m", "integration"],
            "Integration tests"
        )
    
    def run_e2e_tests(self) -> bool:
        """Run end-to-end tests"""
        print("\n" + "="*60)
        print("🌐 Running End-to-End Tests")
        print("="*60)
        
        return self.run_command(
            ["python", "-m", "pytest", "tests/e2e/", "-v", "--tb=short", "-m", "e2e"],
            "End-to-end tests"
        )
    
    def run_ai_worker_tests(self) -> bool:
        """Run AI worker specific tests"""
        print("\n" + "="*60)
        print("🤖 Running AI Worker Tests")
        print("="*60)
        
        # Run AI worker test script
        ai_worker_path = self.project_root / "ai-worker"
        return self.run_command(
            ["python", "test_ai_worker.py"],
            "AI Worker service tests",
            cwd=str(ai_worker_path)
        )
    
    def run_frontend_tests(self) -> bool:
        """Run frontend tests"""
        print("\n" + "="*60)
        print("⚛️ Running Frontend Tests")
        print("="*60)
        
        frontend_path = self.project_root / "frontend"
        
        # Check if npm is available
        npm_check = self.run_command(
            ["npm", "--version"],
            "Checking npm availability",
            cwd=str(frontend_path)
        )
        
        if not npm_check:
            print("⚠️ npm not available, skipping frontend tests")
            return True
        
        # Install dependencies if needed
        if not (frontend_path / "node_modules").exists():
            install_success = self.run_command(
                ["npm", "install"],
                "Installing frontend dependencies",
                cwd=str(frontend_path)
            )
            if not install_success:
                return False
        
        # Run frontend tests
        return self.run_command(
            ["npm", "test", "--", "--watchAll=false"],
            "Frontend tests",
            cwd=str(frontend_path)
        )
    
    def run_linting_and_formatting(self) -> bool:
        """Run code quality checks"""
        print("\n" + "="*60)
        print("🔍 Running Code Quality Checks")
        print("="*60)
        
        # Python linting
        python_lint = self.run_command(
            ["python", "-m", "flake8", "backend/", "ai-worker/src/", "--max-line-length=100"],
            "Python linting"
        )
        
        # Python type checking
        python_types = self.run_command(
            ["python", "-m", "mypy", "backend/src/", "--ignore-missing-imports"],
            "Python type checking"
        )
        
        return python_lint and python_types
    
    def check_test_coverage(self) -> bool:
        """Check test coverage"""
        print("\n" + "="*60)
        print("📊 Checking Test Coverage")
        print("="*60)
        
        return self.run_command(
            ["python", "-m", "pytest", "tests/", "--cov=backend/src", "--cov=ai-worker/src", 
             "--cov-report=html", "--cov-report=term", "--cov-fail-under=70"],
            "Test coverage analysis"
        )
    
    def run_performance_tests(self) -> bool:
        """Run performance tests"""
        print("\n" + "="*60)
        print("⚡ Running Performance Tests")
        print("="*60)
        
        # Simple performance test using pytest-benchmark if available
        try:
            return self.run_command(
                ["python", "-m", "pytest", "tests/", "-m", "performance", "--benchmark-only"],
                "Performance tests"
            )
        except:
            print("⚠️ Performance tests not available (pytest-benchmark not installed)")
            return True
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("\n" + "="*60)
        print("📋 Test Report Generation")
        print("="*60)
        
        # Generate HTML report
        self.run_command(
            ["python", "-m", "pytest", "tests/", "--html=test_report.html", "--self-contained-html"],
            "Generating HTML test report"
        )
        
        print("✅ Test report generated: test_report.html")
    
    def run_all_tests(self, include_e2e: bool = True, include_frontend: bool = True) -> bool:
        """Run all tests"""
        print("🚀 Starting Comprehensive Imprintly Platform Tests")
        print("="*80)
        
        start_time = time.time()
        
        # Setup environment
        self.setup_environment()
        
        # Track results
        results = {}
        
        # Run test suites
        test_suites = [
            ("Unit Tests", self.run_unit_tests),
            ("Integration Tests", self.run_integration_tests),
            ("AI Worker Tests", self.run_ai_worker_tests),
            ("Code Quality", self.run_linting_and_formatting),
        ]
        
        if include_e2e:
            test_suites.append(("End-to-End Tests", self.run_e2e_tests))
        
        if include_frontend:
            test_suites.append(("Frontend Tests", self.run_frontend_tests))
        
        # Optional test suites
        optional_suites = [
            ("Test Coverage", self.check_test_coverage),
            ("Performance Tests", self.run_performance_tests),
        ]
        
        # Run main test suites
        for suite_name, suite_func in test_suites:
            results[suite_name] = suite_func()
        
        # Run optional test suites
        for suite_name, suite_func in optional_suites:
            try:
                results[suite_name] = suite_func()
            except Exception as e:
                print(f"⚠️ {suite_name} skipped: {e}")
                results[suite_name] = True  # Don't fail overall tests
        
        # Generate report
        self.generate_test_report()
        
        # Summary
        end_time = time.time()
        duration = end_time - start_time
        
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        
        passed_suites = sum(1 for success in results.values() if success)
        total_suites = len(results)
        
        for suite_name, success in results.items():
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"{status} {suite_name}")
        
        print(f"\n🎯 Overall: {passed_suites}/{total_suites} test suites passed")
        print(f"⏱️ Total duration: {duration:.2f} seconds")
        
        if passed_suites == total_suites:
            print("🎉 All tests passed! Imprintly platform is ready for deployment.")
            return True
        else:
            print("⚠️ Some tests failed. Please review the results above.")
            return False

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Run Imprintly platform tests")
    parser.add_argument("--unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--e2e", action="store_true", help="Run only end-to-end tests")
    parser.add_argument("--ai-worker", action="store_true", help="Run only AI worker tests")
    parser.add_argument("--frontend", action="store_true", help="Run only frontend tests")
    parser.add_argument("--no-e2e", action="store_true", help="Skip end-to-end tests")
    parser.add_argument("--no-frontend", action="store_true", help="Skip frontend tests")
    parser.add_argument("--coverage", action="store_true", help="Run only coverage analysis")
    parser.add_argument("--quality", action="store_true", help="Run only code quality checks")
    
    args = parser.parse_args()
    
    runner = ImprintlyTestRunner()
    
    # Run specific test suites if requested
    if args.unit:
        success = runner.run_unit_tests()
    elif args.integration:
        success = runner.run_integration_tests()
    elif args.e2e:
        success = runner.run_e2e_tests()
    elif args.ai_worker:
        success = runner.run_ai_worker_tests()
    elif args.frontend:
        success = runner.run_frontend_tests()
    elif args.coverage:
        success = runner.check_test_coverage()
    elif args.quality:
        success = runner.run_linting_and_formatting()
    else:
        # Run all tests
        include_e2e = not args.no_e2e
        include_frontend = not args.no_frontend
        success = runner.run_all_tests(include_e2e=include_e2e, include_frontend=include_frontend)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
