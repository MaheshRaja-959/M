import pytest
import requests
from typing import Dict, Any, List


@pytest.fixture
def api_client():
    """Fixture to provide API client for tests"""
    return FakeStoreAPI()


@pytest.fixture
def sample_product():
    """Fixture to provide sample product data for testing"""
    return {
        "title": "Test Product",
        "price": 10.99,
        "description": "This is a test product for API testing",
        "category": "electronics",
        "image": "https://example.com/product.jpg",
        "rating": {"rate": 4.5, "count": 100}
    }


@pytest.fixture
def valid_product_ids():
    """Fixture to provide list of valid product IDs for testing"""
    return [1, 2, 3, 4, 5]


@pytest.fixture
def robust_api_client():
    """Fixture to provide API client with retry logic"""
    return create_robust_api_client()


class FakeStoreAPI:
    """Simple API client for FakeStore API"""

    def __init__(self, base_url: str = "https://fakestoreapi.com"):
        self.base_url = base_url
        self.session = requests.Session()

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """Make GET request to API"""
        url = f"{self.base_url}{endpoint}"
        return self.session.get(url, **kwargs)

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """Make POST request to API"""
        url = f"{self.base_url}{endpoint}"
        return self.session.post(url, **kwargs)

    def put(self, endpoint: str, **kwargs) -> requests.Response:
        """Make PUT request to API"""
        url = f"{self.base_url}{endpoint}"
        return self.session.put(url, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """Make DELETE request to API"""
        url = f"{self.base_url}{endpoint}"
        return self.session.delete(url, **kwargs)


def validate_product_structure(product: Dict[str, Any]) -> bool:
    """Validate that a product has the required structure"""
    required_fields = ["id", "title", "price", "category", "image", "rating"]

    for field in required_fields:
        if field not in product:
            return False

    if not isinstance(product["rating"], dict):
        return False

    if "rate" not in product["rating"] or "count" not in product["rating"]:
        return False

    return (isinstance(product["id"], int) and
            isinstance(product["title"], str) and
            isinstance(product["price"], (int, float)) and
            isinstance(product["category"], str) and
            isinstance(product["image"], str) and
            isinstance(product["rating"]["rate"], (int, float)) and
            isinstance(product["rating"]["count"], int))


def extract_all_categories(products: List[Dict[str, Any]]) -> List[str]:
    """Extract all unique categories from a list of products"""
    categories = set()
    for product in products:
        if "category" in product and isinstance(product["category"], str):
            categories.add(product["category"])
    return sorted(list(categories))


def create_robust_api_client(base_url: str = "https://fakestoreapi.com"):
    """Create an API client with retry logic"""
    import time

    client = FakeStoreAPI(base_url)

    def retry_request(func, max_retries=3, delay=0.5):
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except requests.RequestException as e:
                    last_exception = e
                    if attempt < max_retries:
                        time.sleep(delay * (2 ** attempt))
                    else:
                        raise e

            raise last_exception

        return wrapper

    original_get = client.get
    original_post = client.post

    client.get = retry_request(original_get)
    client.post = retry_request(original_post)

    return client