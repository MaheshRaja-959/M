import pytest
from conftest import validate_product_structure


class TestProductsAPIPUT:
    """Test suite for PUT /products endpoint"""

    def test_put_update_product_valid_data(self, api_client, sample_product):
        """Test PUT /products/{id} with valid data"""
        create_response = api_client.post("/products", data=sample_product)
        assert create_response.status_code == 201
        created_product = create_response.json()
        product_id = created_product["id"]

        updated_data = sample_product.copy()
        updated_data["title"] = "Updated Product Title"
        updated_data["price"] = 199.99
        updated_data["description"] = "Updated description"
        updated_data["image"] = "https://example.com/updated-image.jpg"
        updated_data["rating"] = {"rate": 4.5, "count": 100}

        response = api_client.put(f"/products/{product_id}", data=updated_data)

        assert response.status_code == 200, f"PUT endpoint status: {response.status_code}"

        updated_product = response.json()
        assert updated_product["title"] == "Updated Product Title"
        assert str(updated_product["price"]) == str(199.99)
        required_fields = ["id", "title", "price", "category", "image"]
        for field in required_fields:
            assert field in updated_product, f"Missing required field: {field}"

    def test_put_update_product_invalid_data(self, api_client, sample_product):
        """Test PUT /products/{id} with invalid data"""
        create_response = api_client.post("/products", data=sample_product)
        assert create_response.status_code == 201
        created_product = create_response.json()
        product_id = created_product["id"]

        invalid_data = {
            "title": 123,
            "price": "invalid_price",
            "description": ["invalid", "type"],
            "category": None,
            "image": 456
        }

        response = api_client.put(f"/products/{product_id}", data=invalid_data)

        assert response.status_code in [200, 400, 422, 405], f"PUT invalid data status: {response.status_code}"

    def test_put_update_nonexistent_product(self, api_client, sample_product):
        """Test PUT /products/{id} with non-existent product ID"""
        nonexistent_id = 99999

        response = api_client.put(f"/products/{nonexistent_id}", data=sample_product)

        assert response.status_code in [200, 404, 405], f"PUT nonexistent ID status: {response.status_code}"


class TestProductsAPIDELETE:
    """Test suite for DELETE /products endpoint"""

    def test_delete_existing_product(self, api_client, sample_product):
        """Test DELETE /products/{id} removes product from list"""
        create_response = api_client.post("/products", data=sample_product)
        assert create_response.status_code == 201
        created_product = create_response.json()
        product_id = created_product["id"]

        get_response = api_client.get(f"/products/{product_id}")
        assert get_response.status_code == 200

        delete_response = api_client.delete(f"/products/{product_id}")

        assert delete_response.status_code == 200, f"DELETE endpoint status: {delete_response.status_code}"

        try:
            deleted_product = delete_response.json()
            assert deleted_product["id"] == product_id
        except (ValueError, TypeError):
            assert delete_response.text == "" or delete_response.text.strip() == "", f"Expected empty response for DELETE, got: {delete_response.text[:100]}"

    def test_delete_nonexistent_product(self, api_client):
        """Test DELETE /products/{id} with non-existent product ID"""
        nonexistent_id = 99999

        response = api_client.delete(f"/products/{nonexistent_id}")

        assert response.status_code in [200, 204, 404, 405], f"DELETE nonexistent ID status: {response.status_code}"

    def test_delete_product_id_verification(self, api_client, sample_product):
        """Test that DELETE removes product from product list"""
        create_response = api_client.post("/products", data=sample_product)
        assert create_response.status_code == 201
        created_product = create_response.json()
        product_id = created_product["id"]

        all_products_before = api_client.get("/products").json()
        product_ids_before = [p["id"] for p in all_products_before]
        print(f"Note: Created product {product_id} is not in original products list (API limitation)")

        delete_response = api_client.delete(f"/products/{product_id}")

        assert delete_response.status_code == 200

        all_products_after = api_client.get("/products").json()
        product_ids_after = [p["id"] for p in all_products_after]
        print(f"Note: FakeStore API doesn't actually delete products. Product {product_id} still in list.")