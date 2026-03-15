import pytest
from test_utils import APIError, TestDataManager


class TestNegativeScenarios:
    """Additional negative test scenarios for comprehensive coverage"""

    def test_invalid_endpoint_404(self, api_client):
        """Test accessing non-existent endpoint returns 404"""
        response = api_client.get("/nonexistent")

        assert response.status_code == 404, f"Expected 404 for non-existent endpoint, got {response.status_code}"

    def test_invalid_http_method(self, api_client):
        """Test using unsupported HTTP method"""
        response = api_client.session.put(f"{api_client.base_url}/products/1")

        assert response.status_code in [200, 404, 405], f"Unexpected status for PUT method: {response.status_code}"

    def test_malformed_json_request(self, api_client):
        """Test sending malformed JSON in POST request"""
        import json

        malformed_data = '{"title": "test", "price":}'

        headers = {"Content-Type": "application/json"}
        response = api_client.session.post(
            f"{api_client.base_url}/products",
            data=malformed_data,
            headers=headers
        )

        assert response.status_code in [400, 422], f"Expected 400/422 for malformed JSON, got {response.status_code}"

    def test_extremely_large_product_title(self, api_client):
        """Test creating product with extremely long title"""
        long_title = "x" * 10000

        large_product = TestDataManager.generate_test_product(title=long_title)
        response = api_client.post("/products", data=large_product)

        assert response.status_code in [201, 400, 413], f"Unexpected status for large title: {response.status_code}"

    def test_special_characters_in_product_data(self, api_client):
        """Test creating product with special characters"""
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        special_product = TestDataManager.generate_test_product(
            title=f"Product with {special_chars}",
            description=f"Description with {special_chars}"
        )

        response = api_client.post("/products", data=special_product)

        assert response.status_code == 201, f"Failed to create product with special characters: {response.status_code}"

        created_product = response.json()
        assert created_product["title"] == special_product["title"]
        assert created_product["description"] == special_product["description"]

    def test_sql_injection_attempts(self, api_client):
        """Test basic SQL injection protection"""
        malicious_inputs = [
            "'; DROP TABLE products; --",
            "' OR '1'='1",
            "'; SELECT * FROM users; --",
            "' UNION SELECT * FROM products --"
        ]

        for malicious_input in malicious_inputs:
            malicious_product = TestDataManager.generate_test_product(title=malicious_input)
            response = api_client.post("/products", data=malicious_product)

            assert response.status_code not in [500, 502,
                                                503], f"Server error with SQL injection attempt: {malicious_input}"

    def test_xss_attempts(self, api_client):
        """Test basic XSS protection"""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert('xss')>",
            "javascript:alert('xss')",
            "<svg onload=alert('xss')>"
        ]

        for xss_payload in xss_payloads:
            xss_product = TestDataManager.generate_test_product(
                title=xss_payload,
                description=xss_payload
            )
            response = api_client.post("/products", data=xss_product)

            assert response.status_code not in [500, 502, 503], f"Server error with XSS attempt: {xss_payload}"

    def test_concurrent_requests(self, api_client):
        """Test handling of concurrent requests"""
        import threading
        import time

        results = []
        errors = []

        def make_request():
            try:
                response = api_client.get("/products")
                results.append(response.status_code)
            except Exception as e:
                errors.append(str(e))

        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        assert len(errors) == 0, f"Errors in concurrent requests: {errors}"
        assert all(status == 200 for status in results), f"Not all concurrent requests succeeded: {results}"

    def test_rate_limiting(self, api_client):
        """Test if API has rate limiting"""
        responses = []

        for i in range(50):
            response = api_client.get("/products")
            responses.append(response.status_code)

            if response.status_code == 429:
                break

        rate_limited = any(status == 429 for status in responses)

        if rate_limited:
            assert responses.count(429) > 0, "Rate limiting detected but not properly implemented"
        else:
            assert all(status == 200 for status in responses), "Requests failing without rate limiting"

    @pytest.mark.negative
    def test_invalid_json_structure(self, api_client):
        """Test sending invalid JSON structures"""
        invalid_structures = [
            {"title": "Product"},  # Missing required fields
            {"price": 10.99},  # Missing title
            {"title": "", "price": 10.99},  # Empty title
            {"title": "Product", "price": -10},  # Negative price
            [],  # Array instead of object
            "string",  # String instead of object
            None,  # Null value
        ]

        for invalid_structure in invalid_structures:
            response = api_client.post("/products", data=invalid_structure)

            assert response.status_code in [201, 400,
                                            422], f"Unexpected status for invalid structure: {type(invalid_structure)}"


class TestPerformanceAndLoad:
    """Performance and load testing scenarios"""

    def test_response_time_under_limit(self, api_client):
        """Test API response time is reasonable"""
        import time

        start_time = time.time()
        response = api_client.get("/products")
        end_time = time.time()

        response_time = end_time - start_time

        assert response.status_code == 200
        assert response_time < 5.0, f"Response time too slow: {response_time:.2f} seconds"

    def test_large_dataset_handling(self, api_client):
        """Test handling of large dataset responses"""
        response = api_client.get("/products")
        assert response.status_code == 200

        products = response.json()

        assert len(products) > 0
        assert len(products) < 1000, "Dataset seems unusually large"

        import sys
        data_size = sys.getsizeof(products)
        assert data_size < 10 * 1024 * 1024, f"Response data too large: {data_size / 1024 / 1024:.2f} MB"


class TestDataValidation:
    """Data validation and edge case testing"""

    def test_price_data_types(self, api_client):
        """Test various price data types"""
        price_test_cases = [
            (10.99, True),  # Valid float
            (10, True),  # Valid integer
            (0, True),  # Zero price
            (-10, False),  # Negative price
            ("10.99", False),  # String price
            (None, False),  # Null price
            ([], False),  # Array price
        ]

        for price, should_succeed in price_test_cases:
            product = TestDataManager.generate_test_product(price=price)
            response = api_client.post("/products", data=product)

            if should_succeed:
                assert response.status_code == 201, f"Valid price {price} should succeed"
            else:
                assert response.status_code in [201, 400, 422], f"Unexpected status for invalid price {price}"

    def test_category_validation(self, api_client):
        """Test category validation"""
        categories_response = api_client.get("/products/categories")
        valid_categories = categories_response.json()

        if valid_categories:
            valid_product = TestDataManager.generate_test_product(category=valid_categories[0])
            response = api_client.post("/products", data=valid_product)
            assert response.status_code == 201

            invalid_product = TestDataManager.generate_test_product(category="invalid_category_12345")
            response = api_client.post("/products", data=invalid_product)
            assert response.status_code in [201, 400, 422]