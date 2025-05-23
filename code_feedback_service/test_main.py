import pytest
from main import app # Import the Flask app from your main.py

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_analyze_endpoint(client):
    """Test the /analyze endpoint."""
    # Send a POST request to /analyze with a dummy JSON payload
    response = client.post('/analyze', json={'pages': ['dummy page data']})

    # Assert that the response status code is 200
    assert response.status_code == 200

    # Assert that the response JSON matches the expected output
    expected_json = {'feedback': 'Analysis pending'}
    assert response.get_json() == expected_json
