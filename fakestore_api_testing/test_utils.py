import requests
import time
from typing import Any, List, Optional


class APIError(Exception):
    """Custom exception for API-related errors"""

    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[requests.Response] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class TestDataManager:
    """Utility class for managing test data and validation"""

    @staticmethod
    def generate_test_product(**overrides):
        """Generate a test product with optional overrides"""
        base_product = {
            "title": "Test Product",
            "price": 10.99,
            "description": "This is a test product",
            "category": "electronics",
            "image": "https://example.com/product.jpg",
            "rating": {"rate": 4.5, "count": 100}
        }

        base_product.update(overrides)
        return base_product

    @staticmethod
    def validate_product_structure(product):
        """Validate that a product has the required structure"""
        required_fields = ["id", "title", "price", "category", "image", "rating"]

        for field in required_fields:
            if field not in product:
                return False

        if not isinstance(product["id"], int) or product["id"] <= 0:
            return False

        if not isinstance(product["title"], str) or not product["title"].strip():
            return False

        if not isinstance(product["price"], (int, float)) or product["price"] <= 0:
            return False

        if not isinstance(product["category"], str) or not product["category"].strip():
            return False

        if not isinstance(product["image"], str) or not product["image"].strip():
            return False

        rating = product["rating"]
        if not isinstance(rating, dict) or "rate" not in rating or "count" not in rating:
            return False

        rate = rating["rate"]
        count = rating["count"]

        if not isinstance(rate, (int, float)) or not (0 <= rate <= 5):
            return False

        if not isinstance(count, int) or count < 0:
            return False

        return True

    @staticmethod
    def extract_all_categories(products):
        """Extract all unique categories from a list of products"""
        categories = set()
        for product in products:
            if "category" in product and isinstance(product["category"], str):
                categories.add(product["category"])
        return sorted(list(categories))

    @staticmethod
    def get_sample_product_ids(count=5):
        """Get a list of sample product IDs for testing"""
        return list(range(1, count + 1))

    @staticmethod
    def validate_price(price):
        """Validate price data type and value"""
        if not isinstance(price, (int, float)):
            return False
        return price >= 0

    @staticmethod
    def validate_category(category):
        """Validate category data type and value"""
        return isinstance(category, str) and len(category.strip()) > 0


def handle_api_response(response):
    """Handle API response with error checking"""
    if response.status_code >= 400:
        raise APIError(
            f"API request failed with status {response.status_code}",
            status_code=response.status_code,
            response=response
        )

    try:
        return response.json()
    except ValueError as e:
        if response.text.strip():
            raise APIError(f"Invalid JSON response: {e}", response=response)
        return {}


def retry_on_failure(max_retries=3, delay=1.0):
    """Decorator to retry function calls on failure"""

    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except (requests.RequestException, APIError) as e:
                    last_exception = e
                    if attempt < max_retries:
                        time.sleep(delay * (2 ** attempt))
                    else:
                        raise e

            raise last_exception

        return wrapper

    return decorator


def create_robust_api_client(base_url="https://fakestoreapi.com"):
    """Create an API client with retry logic"""
    from conftest import FakeStoreAPI

    client = FakeStoreAPI()

    original_get = client.get
    original_post = client.post

    @retry_on_failure(max_retries=3, delay=0.5)
    def robust_get(*args, **kwargs):
        return original_get(*args, **kwargs)

    @retry_on_failure(max_retries=3, delay=0.5)
    def robust_post(*args, **kwargs):
        return original_post(*args, **kwargs)

    client.get = robust_get
    client.post = robust_post

    return client


def measure_response_time(func, *args, **kwargs):
    """Measure the response time of a function call"""
    start_time = time.time()
    result = func(*args, **kwargs)
    end_time = time.time()

    response_time = end_time - start_time
    return result, response_time


def validate_response_structure(response, expected_keys):
    """Validate that response contains expected keys"""
    for key in expected_keys:
        if key not in response:
            return False
    return True


def create_test_data_variants(base_product):
    """Create multiple variants of test data for comprehensive testing"""
    variants = []

    price_variants = [9.99, 10.00, 99.99, 1000.00]
    title_variants = ["Short", "Medium Length Title",
                      "This is a very long product title that tests boundary conditions"]

    for price in price_variants:
        for title in title_variants:
            variant = base_product.copy()
            variant["price"] = price
            variant["title"] = title
            variants.append(variant)

    return variants