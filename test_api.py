import requests
import json

# Configuración
BASE_URL = "http://localhost:5000"  # Cambiar por URL de Elastic Beanstalk
APP_UUID = "12345678-1234-1234-1234-123456789012"

def test_health():
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health Check: {response.status_code} - {response.json()}")

def test_add_email():
    data = {
        "email": "spam@ejemplo.com",
        "app_uuid": APP_UUID,
        "blocked_reason": "Usuario reportado por spam"
    }
    response = requests.post(f"{BASE_URL}/blacklists", json=data)
    print(f"Add Email: {response.status_code} - {response.json()}")

def test_check_email():
    email = "spam@ejemplo.com"
    response = requests.get(f"{BASE_URL}/blacklists/{email}?app_uuid={APP_UUID}")
    print(f"Check Email: {response.status_code} - {response.json()}")

def test_list_emails():
    response = requests.get(f"{BASE_URL}/blacklists?app_uuid={APP_UUID}")
    print(f"List Emails: {response.status_code} - {response.json()}")

if __name__ == "__main__":
    print("=== Pruebas API Blacklist Service ===")
    test_health()
    test_add_email()
    test_check_email()
    test_list_emails()