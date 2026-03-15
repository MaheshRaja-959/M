import pytest
from conftest import validate_product_structure, extract_all_categories


class TestProductsAPI:
    """Test suite for FakeStore Products API endpoints"""

    def test_get_all_products_returns_list(self, api_client):
        """Test GET /products returns a list of products"""
        response = api_client.get("/products")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        products = response.json()
        assert isinstance(products, list), "Response should be a list"
        assert len(products) > 0, "Products list should not be empty"

    def test_get_all_products_valid_structure(self, api_client):
        """Test GET /products returns products with valid structure"""
        response = api_client.get("/products")

        assert response.status_code == 200

        products = response.json()

        for i, product in enumerate(products[:5]):
            assert validate_product_structure(product), f"Product {i} has invalid structure"

    def test_get_all_products_required_fields(self, api_client):
        """Test GET /products returns products with all required fields"""
        response = api_client.get("/products")

        assert response.status_code == 200

        products = response.json()
        sample_product = products[0]

        required_fields = ["id", "title", "price", "category", "image", "rating"]
        for field in required_fields:
            assert field in sample_product, f"Missing required field: {field}"

        assert "rate" in sample_product["rating"], "Missing rating.rate"
        assert "count" in sample_product["rating"], "Missing rating.count"

    def test_get_single_product_by_id(self, api_client, valid_product_ids):
        """Test GET /products/{id} returns correct product data"""
        product_id = valid_product_ids[0]

        response = api_client.get(f"/products/{product_id}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        product = response.json()
        assert product["id"] == product_id, f"Expected product ID {product_id}, got {product['id']}"
        assert validate_product_structure(product), "Product has invalid structure"

    def test_get_single_product_data_consistency(self, api_client, valid_product_ids):
        """Test that single product data matches data from all products list"""
        product_id = valid_product_ids[1]

        single_response = api_client.get(f"/products/{product_id}")
        assert single_response.status_code == 200

        all_response = api_client.get("/products")
        assert all_response.status_code == 200

        single_product = single_response.json()
        all_products = all_response.json()

        matching_product = None
        for product in all_products:
            if product["id"] == product_id:
                matching_product = product
                break

        assert matching_product is not None, f"Product {product_id} not found in all products list"
        assert single_product == matching_product, "Product data should be consistent between endpoints"

    def test_get_single_product_invalid_id(self, api_client):
        """Test negative case: GET /products/{id} with invalid product ID"""
        invalid_id = 99999

        response = api_client.get(f"/products/{invalid_id}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        try:
            product = response.json()
            assert product is None or product == {}, f"Expected null/empty response for invalid ID, got {product}"
        except (ValueError, TypeError):
            assert response.text == "", f"Expected empty response for invalid ID, got: {response.text[:100]}"

    def test_get_single_product_negative_id(self, api_client):
        """Test negative case: GET /products/{id} with negative ID"""
        negative_id = -1

        response = api_client.get(f"/products/{negative_id}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        try:
            product = response.json()
            assert product is None or product == {}, f"Expected null/empty response for negative ID, got {product}"
        except (ValueError, TypeError):
            assert response.text == "", f"Expected empty response for negative ID, got: {response.text[:100]}"

    def test_get_single_product_zero_id(self, api_client):
        """Test negative case: GET /products/{id} with ID 0"""
        zero_id = 0

        response = api_client.get(f"/products/{zero_id}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        try:
            product = response.json()
            assert product is None or product == {}, f"Expected null/empty response for ID 0, got {product}"
        except (ValueError, TypeError):
            assert response.text == "", f"Expected empty response for ID 0, got: {response.text[:100]}"

    def test_post_create_product(self, api_client, sample_product):
        """Test POST /products creates a new product with ID"""
        response = api_client.post("/products", data=sample_product)

        assert response.status_code == 201, f"Expected status 201, got {response.status_code}"

        created_product = response.json()

        assert "id" in created_product, "Created product should have an ID"
        assert isinstance(created_product["id"], int), "Product ID should be an integer"
        assert created_product["id"] > 0, "Product ID should be positive"

        assert created_product["title"] == sample_product["title"]
        assert str(created_product["price"]) == str(sample_product["price"])
        assert created_product["category"] == sample_product["category"]

    def test_post_create_product_missing_fields(self, api_client):
        """Test negative case: POST /products with missing required fields"""
        incomplete_product = {
            "title": "Incomplete Product"
        }

        response = api_client.post("/products", data=incomplete_product)

        assert response.status_code in [201, 400, 422], f"Unexpected status code: {response.status_code}"

    def test_post_create_product_invalid_data(self, api_client):
        """Test negative case: POST /products with invalid data types"""
        invalid_product = {
            "title": 123,
            "price": "not_a_number",
            "description": ["invalid", "type"],
            "category": None,
            "image": 456
        }

        response = api_client.post("/products", data=invalid_product)

        assert response.status_code in [201, 400, 422], f"Unexpected status code: {response.status_code}"

    def test_get_categories_returns_list(self, api_client):
        """Test GET /products/categories returns list of categories"""
        response = api_client.get("/products/categories")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        categories = response.json()
        assert isinstance(categories, list), "Categories should be a list"
        assert len(categories) > 0, "Categories list should not be empty"

        for category in categories:
            assert isinstance(category, str), f"Category should be string, got {type(category)}"

    def test_get_categories_valid_categories(self, api_client):
        """Test GET /products/categories returns valid categories"""
        response = api_client.get("/products")
        assert response.status_code == 200

        products = response.json()
        expected_categories = extract_all_categories(products)

        categories_response = api_client.get("/products/categories")
        assert categories_response.status_code == 200

        actual_categories = categories_response.json()

        for category in actual_categories:
            assert category in expected_categories, f"Unexpected category: {category}"

    def test_get_products_by_category(self, api_client):
        """Test GET /products/category/{category} filters products correctly"""
        categories_response = api_client.get("/products/categories")
        assert categories_response.status_code == 200

        categories = categories_response.json()
        test_category = categories[0]

        response = api_client.get(f"/products/category/{test_category}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        filtered_products = response.json()
        assert isinstance(filtered_products, list), "Filtered products should be a list"

        for product in filtered_products:
            assert validate_product_structure(product), f"Product has invalid structure"
            assert product[
                       "category"] == test_category, f"Product category mismatch: expected {test_category}, got {product['category']}"

    def test_get_products_by_invalid_category(self, api_client):
        """Test negative case: GET /products/category/{category} with invalid category"""
        invalid_category = "nonexistent_category"

        response = api_client.get(f"/products/category/{invalid_category}")

        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        products = response.json()
        assert isinstance(products, list), "Should return a list"
        assert len(products) == 0, "Should return empty list for non-existent category"

    def test_get_products_by_category_case_sensitivity(self, api_client):
        """Test category filtering case sensitivity"""
        categories_response = api_client.get("/products/categories")
        assert categories_response.status_code == 200

        categories = categories_response.json()
        if len(categories) > 0:
            original_category = categories[0]

            different_case = original_category.upper() if original_category != original_category.upper() else original_category.lower()

            response = api_client.get(f"/products/category/{different_case}")

            assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    @pytest.mark.parametrize("product_id", [1, 2, 3, 4, 5])
    def test_get_multiple_products(self, api_client, product_id):
        """Test getting multiple specific products"""
        response = api_client.get(f"/products/{product_id}")

        assert response.status_code == 200, f"Failed to get product {product_id}"

        product = response.json()
        assert product["id"] == product_id, f"Product ID mismatch for {product_id}"
        assert validate_product_structure(product), f"Product {product_id} has invalid structure"
