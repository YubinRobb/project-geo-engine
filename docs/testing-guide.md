# Imprintly Platform Testing Guide

Comprehensive testing guide for the Imprintly platform covering unit tests, integration tests, end-to-end tests, and component integration.

## 🎯 Testing Overview

The Imprintly platform uses a multi-layered testing strategy:

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete user workflows
- **Component Integration**: Test service integration

## 🚀 Quick Start

### Run All Tests
```bash
# Run comprehensive test suite
python run_tests.py

# Run without E2E tests (faster)
python run_tests.py --no-e2e

# Run without frontend tests
python run_tests.py --no-frontend
```

### Run Specific Test Types
```bash
# Unit tests only
python run_tests.py --unit

# Integration tests only
python run_tests.py --integration

# End-to-end tests only
python run_tests.py --e2e

# AI worker tests only
python run_tests.py --ai-worker

# Code quality checks only
python run_tests.py --quality
```

### Component Integration
```bash
# Start all services and test integration
python integrate_components.py
```

## 📁 Test Structure

```
tests/
├── conftest.py                 # Shared fixtures and configuration
├── unit/                       # Unit tests
│   ├── backend/               # Backend unit tests
│   │   └── test_api_endpoints.py
│   └── ai_worker/             # AI worker unit tests
│       └── test_job_processor.py
├── integration/               # Integration tests
│   └── test_full_platform.py
└── e2e/                       # End-to-end tests
    └── test_complete_workflow.py
```

## 🧪 Unit Tests

### Backend Unit Tests

Test individual API endpoints, services, and utilities:

```bash
# Run backend unit tests
pytest tests/unit/backend/ -v

# Run specific test file
pytest tests/unit/backend/test_api_endpoints.py -v

# Run with coverage
pytest tests/unit/backend/ --cov=backend/src --cov-report=html
```

### AI Worker Unit Tests

Test AI worker components in isolation:

```bash
# Run AI worker unit tests
pytest tests/unit/ai_worker/ -v

# Test specific component
pytest tests/unit/ai_worker/test_job_processor.py::TestJobProcessor::test_process_generate_draft_job -v
```

## 🔗 Integration Tests

Test component interactions and data flow:

```bash
# Run integration tests
pytest tests/integration/ -v -m integration

# Run specific integration test
pytest tests/integration/test_full_platform.py::TestImprintlyIntegration::test_project_crud_operations -v
```

### Integration Test Features

- **Database Integration**: Tests with real database connections
- **API Integration**: Tests complete API workflows
- **Service Integration**: Tests service-to-service communication
- **Authentication Flow**: Tests complete auth workflows

## 🌐 End-to-End Tests

Test complete user workflows from frontend to backend:

```bash
# Run E2E tests
pytest tests/e2e/ -v -m e2e

# Run specific E2E workflow
pytest tests/e2e/test_complete_workflow.py::TestCompleteUserWorkflow::test_complete_content_creation_workflow -v
```

### E2E Test Coverage

- **User Registration/Login**: Complete authentication flow
- **Project Management**: Create, read, update, delete projects
- **Content Generation**: Full content creation workflow
- **AI Job Processing**: Test AI worker integration
- **Error Handling**: Test error scenarios

## 🔧 Test Configuration

### Environment Variables

Set these environment variables for testing:

```bash
# Test environment
export PYTHON_ENV=test
export NODE_ENV=test
export LOG_LEVEL=WARNING

# Test database
export TEST_DATABASE_URL=sqlite:///test_imprintly.db

# Test API
export TEST_API_BASE_URL=http://localhost:8000

# Mock credentials (for testing only)
export DEEPSEEK_API_KEY=test_key
export SUPABASE_URL=https://test.supabase.co
export SUPABASE_SERVICE_KEY=test_service_key
```

### Pytest Configuration

The `pytest.ini` file contains:

- Test discovery patterns
- Coverage configuration
- Test markers
- Timeout settings
- Warning filters

## 🎭 Mocking and Fixtures

### Available Fixtures

- `http_client`: HTTP client for API testing
- `mock_supabase_client`: Mocked Supabase client
- `mock_deepseek_client`: Mocked DeepSeek client
- `test_user_data`: Sample user data
- `test_project_data`: Sample project data
- `authenticated_client`: Pre-authenticated HTTP client

### Using Mocks

```python
@patch('src.api.v1.projects.get_supabase_client')
def test_create_project(mock_supabase, client):
    # Mock database response
    mock_table = Mock()
    mock_supabase.return_value.table.return_value = mock_table
    mock_table.insert.return_value = mock_table
    mock_table.execute.return_value = Mock(data=[{"id": "test-id"}])
    
    # Test the endpoint
    response = client.post("/api/v1/projects/", json=project_data)
    assert response.status_code == 201
```

## 📊 Test Coverage

### Coverage Reports

```bash
# Generate HTML coverage report
pytest tests/ --cov=backend/src --cov=ai-worker/src --cov-report=html

# View coverage in terminal
pytest tests/ --cov=backend/src --cov=ai-worker/src --cov-report=term

# Generate XML coverage report (for CI)
pytest tests/ --cov=backend/src --cov=ai-worker/src --cov-report=xml
```

### Coverage Targets

- **Minimum Coverage**: 70%
- **Target Coverage**: 85%
- **Critical Components**: 95%

## ⚡ Performance Testing

### Running Performance Tests

```bash
# Run performance tests
pytest tests/ -m performance --benchmark-only

# Generate performance report
pytest tests/ --benchmark-only --benchmark-html=benchmark_report.html
```

### Performance Benchmarks

- API response times < 200ms
- Database queries < 100ms
- AI worker job processing < 30s

## 🔍 Code Quality

### Linting and Formatting

```bash
# Python linting
flake8 backend/ ai-worker/src/ --max-line-length=100

# Type checking
mypy backend/src/ --ignore-missing-imports

# Code formatting
black backend/ ai-worker/src/
isort backend/ ai-worker/src/
```

### Quality Gates

- No linting errors
- Type checking passes
- Code coverage > 70%
- All tests pass

## 🚀 Continuous Integration

### GitHub Actions Workflow

```yaml
name: Test Suite
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install -r ai-worker/requirements.txt
      - name: Run tests
        run: python run_tests.py --no-e2e
```

## 🐛 Debugging Tests

### Debug Failed Tests

```bash
# Run with detailed output
pytest tests/unit/backend/test_api_endpoints.py::test_create_project -vvv -s

# Drop into debugger on failure
pytest tests/unit/backend/test_api_endpoints.py::test_create_project --pdb

# Run only failed tests
pytest --lf
```

### Common Issues

1. **Database Connection**: Ensure test database is accessible
2. **Environment Variables**: Check all required env vars are set
3. **Service Dependencies**: Ensure external services are mocked
4. **Async Tests**: Use `@pytest.mark.asyncio` for async tests

## 📝 Writing New Tests

### Test Naming Convention

```python
# Unit tests
def test_create_project_success():
def test_create_project_invalid_data():
def test_get_project_not_found():

# Integration tests
def test_complete_project_workflow():
def test_api_database_integration():

# E2E tests
def test_user_registration_to_content_generation():
```

### Test Structure

```python
class TestProjectAPI:
    """Test project-related API endpoints"""
    
    @pytest.fixture
    def sample_project_data(self):
        return {"name": "Test Project", "description": "Test"}
    
    def test_create_project_success(self, client, sample_project_data):
        # Arrange
        # Act
        response = client.post("/api/v1/projects/", json=sample_project_data)
        # Assert
        assert response.status_code == 201
```

## 🎯 Best Practices

1. **Test Independence**: Each test should be independent
2. **Clear Assertions**: Use descriptive assertion messages
3. **Mock External Services**: Don't rely on external APIs
4. **Test Data**: Use factories for consistent test data
5. **Cleanup**: Always clean up test data
6. **Documentation**: Document complex test scenarios

## 📞 Support

For testing issues:

1. Check the test logs for detailed error messages
2. Verify environment configuration
3. Ensure all dependencies are installed
4. Review the testing documentation
5. Open an issue with test failure details
