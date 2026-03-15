# FakeStore API Test Automation

A comprehensive pytest-based test suite for the FakeStore API demonstrating API testing best practices, error handling, and robust test design.

## Assignment Objectives

This project addresses the assessment requirements:

1. ✅ **GET /products** - Verify endpoint returns list of products with valid structure
2. ✅ **GET /products/{id}** - Verify fetching single product by ID returns correct data
3. ✅ **POST /products** - Verify creating new product returns created object with ID
4. ✅ **GET /products/categories** - Verify all product categories are returned
5. ✅ **GET /products/category/{category}** - Verify filtering products by category works correctly
6. ✅ **Negative test cases** - Invalid product IDs, malformed data, error handling
7. ✅ **Reusable fixtures and helpers** - Comprehensive test utilities and fixtures

## Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd fakestore_api_testing
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run tests**
   ```bash
   pytest
   ```

### Run Specific Test Categories

```bash
# Run all tests with verbose output
pytest -v

# Run only basic API tests
pytest test_products_api.py -v

# Run PUT/DELETE API tests
pytest test_products_put_delete.py -v

# Run advanced negative scenarios
pytest test_advanced_scenarios.py -v

# Run only smoke tests
pytest -m smoke -v

# Run with HTML report
pytest --html=reports/report.html

# Run with self-contained HTML report
pytest --html=reports/report.html --self-contained-html

# Run with Allure report
pytest --alluredir=allure-results

# Run with coverage
pytest --cov=. --cov-report=html
```

### Generate Allure Report

```bash
# Install Allure command line tool (optional)
# Download from: https://github.com/allure-framework/allure2/releases

# Generate and serve Allure report (if allure command is available)
allure serve allure-results

# Alternative: Generate static HTML report
allure generate allure-results -o allure-report --clean
```

## 📁 Project Structure

```
fakestore_api_testing/
├── conftest.py                    # Shared fixtures and test utilities
├── test_products_api.py          # Core API test scenarios (assessment requirements)
├── test_advanced_scenarios.py    # Additional negative and performance tests
├── test_products_put_delete.py   # PUT and DELETE API test scenarios
├── test_utils.py                 # Helper functions and error handling
├── requirements.txt              # Python dependencies
├── pytest.ini                  # Pytest configuration
├── README.md                    # This file
├── run_and_report.py            # Test execution and reporting script
├── simple_report_generator.py   # HTML report generation utility
├── SUBMISSION_SUMMARY.md        # Project submission summary
├── .venv/                       # Virtual environment (auto-created)
├── .pytest_cache/               # Pytest cache (auto-created)
├── __pycache__/                 # Python cache (auto-created)
├── .idea/                       # IDE configuration (auto-created)
├── allure-results/              # Allure test results (auto-created)
└── reports/                     # Generated test reports (auto-created)
    ├── report.html              # HTML test report
    └── assets/                  # Report styling assets
```

## 🧪 Test Coverage

### Core API Tests (`test_products_api.py`)
- **Positive test cases** for all required endpoints
- **Data validation** and structure verification
- **Consistency checks** between endpoints
- **Multiple product validation** with parametrization

### PUT/DELETE API Tests (`test_products_put_delete.py`)
- **PUT /products/{id}** - Update existing products
- **DELETE /products/{id}** - Delete products
- **Validation** of update and delete operations
- **Error handling** for non-existent products

### Advanced Scenarios (`test_advanced_scenarios.py`)
- **Negative test cases**: Invalid IDs, malformed data, error conditions
- **Security testing**: Basic XSS and SQL injection protection
- **Performance testing**: Response times and concurrent requests
- **Load testing**: Rate limiting and large dataset handling
- **Edge cases**: Special characters, data type validation

### Key Features Demonstrated

1. **Pytest Fixtures**
   - `api_client`: Reusable API client instance
   - `sample_product`: Test data generation
   - `valid_product_ids`: Known good test data
   - `robust_api_client`: Client with retry logic

2. **Error Handling**
   - Custom `APIError` exception class
   - Response validation with `handle_api_response()`
   - Retry mechanism with exponential backoff

3. **Test Data Management**
   - `TestDataManager` class for dynamic test data
   - Product structure validation
   - Price and rating validation utilities

4. **Advanced Testing Techniques**
   - Parametrized testing for multiple scenarios
   - Markers for test categorization (`@pytest.mark.negative`)
   - Concurrent request testing
   - Performance benchmarking

## 📊 Test Results Example

```bash
$ pytest -v

============================= test session starts ==============================
collected 41 items

test_products_api.py::TestProductsAPI::test_get_all_products_returns_list PASSED [  2%]
test_products_api.py::TestProductsAPI::test_get_all_products_valid_structure PASSED [  4%]
test_products_api.py::TestProductsAPI::test_get_single_product_by_id PASSED [  7%]
test_products_api.py::TestProductsAPI::test_post_create_product PASSED [  9%]
test_products_api.py::TestProductsAPI::test_get_categories_returns_list PASSED [ 12%]
test_products_api.py::TestProductsAPI::test_get_products_by_category PASSED [ 14%]
test_products_api.py::TestProductsAPI::test_get_single_product_invalid_id PASSED [ 17%]
...
test_products_put_delete.py::TestProductsAPIPUT::test_put_update_product_valid_data PASSED [ 87%]
test_products_put_delete.py::TestProductsAPIDELETE::test_delete_existing_product PASSED [ 95%]
test_advanced_scenarios.py::TestNegativeScenarios::test_invalid_endpoint_404 PASSED [ 97%]
test_advanced_scenarios.py::TestPerformanceAndLoad::test_response_time_under_limit PASSED [100%]

============================== 41 passed in 32.46s ==============================
```

## 🔧 Configuration

### Pytest Configuration (`pytest.ini`)
- HTML reporting enabled
- JSON reporting for CI/CD integration
- Code coverage tracking
- Custom test markers
- Strict configuration for consistency

### Dependencies (`requirements.txt`)
- **pytest 7.0+**: Modern pytest features
- **requests**: HTTP client library
- **pytest-html**: HTML test reports
- **pytest-json-report**: JSON reports for automation
- **pytest-cov**: Code coverage reporting
- **pydantic**: Data validation (optional for future enhancements)
- **allure-pytest**: Allure reporting framework integration

## Assessment Requirements 

| Requirement | Implementation | Status |
|-------------|----------------|--------|
| GET /products validation | `test_get_all_products_*` methods | ✅ Complete |
| GET /products/{id} validation | `test_get_single_product_*` methods | ✅ Complete |
| POST /products validation | `test_post_create_product_*` methods | ✅ Complete |
| PUT /products/{id} validation | `test_put_update_product_*` methods | ✅ Complete |
| DELETE /products/{id} validation | `test_delete_*` methods | ✅ Complete |
| GET /products/categories validation | `test_get_categories_*` methods | ✅ Complete |
| GET /products/category/{category} validation | `test_get_products_by_category_*` methods | ✅ Complete |
| Negative test cases | Multiple negative tests in both files | ✅ Complete |
| Reusable fixtures/helpers | `conftest.py` and `test_utils.py` | ✅ Complete |
| Proper assertions | Comprehensive assertions throughout | ✅ Complete |
| Error handling | Custom exceptions and retry logic | ✅ Complete |

## 🔍 Test Strategy

### 1. **Happy Path Testing**
- Verify all endpoints work with valid data
- Ensure data structure consistency
- Validate business logic (category filtering, etc.)

### 2. **Negative Testing**
- Invalid input validation
- Error response handling
- Edge case coverage

### 3. **Integration Testing**
- Cross-endpoint data consistency
- Workflow validation (create → read → validate)

### 4. **Non-Functional Testing**
- Performance benchmarks
- Concurrent request handling
- Error recovery mechanisms

## 🚀 Advanced Features

### Custom Assertions
```python
# Product structure validation
assert validate_product_structure(product), "Product has invalid structure"

# Rating validation
assert TestDataManager.validate_rating(product["rating"]), "Invalid rating structure"
```

### Retry Logic
```python
@retry_on_failure(max_retries=3, delay=0.5)
def robust_get(*args, **kwargs):
    return original_get(*args, **kwargs)
```

### Data-Driven Testing
```python
@pytest.mark.parametrize("product_id", [1, 2, 3, 4, 5])
def test_get_multiple_products(self, api_client, product_id):
    
#Test multiple product IDs
```

## 📈 Extensibility

This framework is designed for easy extension:

1. **Add new endpoints**: Create new test methods in appropriate classes
2. **Add validation rules**: Extend `TestDataManager` class
3. **Add environments**: Modify `FakeStoreAPI` base URL
4. **Add reporting**: Extend pytest configuration
5. **Add authentication**: Add to `FakeStoreAPI` class

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Network Issues**: Check internet connection for API access
   ```bash
   curl https://fakestoreapi.com/products
   ```

3. **Permission Errors**: Ensure write access for reports directory
   ```bash
   mkdir -p reports
   chmod 755 reports
   ```

### Debug Mode
```bash
# Run with debug output
pytest -v -s --tb=short

# Run specific test with debugging
pytest test_products_api.py::TestProductsAPI::test_get_all_products_returns_list -v -s
```
requirements.txt
pytest>=7.0.0
requests>=2.28.0
pytest-html>=3.1.1
pytest-json-report>=1.5.0
pytest-cov>=4.0.0
pydantic>=1.10.0

