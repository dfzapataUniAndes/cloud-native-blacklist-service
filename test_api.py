import requests
import json

# Configuración
BASE_URL = "http://localhost:5000"  # Cambiar por URL de Elastic Beanstalk
APP_UUID = "12345678-1234-1234-1234-123456789012"

def get_token():
    """Obtener token JWT para autenticación"""
    response = requests.post(f"{BASE_URL}/auth/token")
    if response.status_code == 200:
        return response.json()['access_token']
    return None

def test_health():
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health Check: {response.status_code} - {response.json()}")

def test_add_email(token):
    headers = {'Authorization': f'Bearer {token}'}
    data = {
        "email": "spam@ejemplo.com",
        "app_uuid": APP_UUID,
        "blocked_reason": "Usuario reportado por spam"
    }
    response = requests.post(f"{BASE_URL}/blacklists", json=data, headers=headers)
    print(f"Add Email: {response.status_code} - {response.json()}")

def test_check_email(token):
    headers = {'Authorization': f'Bearer {token}'}
    email = "spam@ejemplo.com"
    response = requests.get(f"{BASE_URL}/blacklists/{email}", headers=headers)
    print(f"Check Email: {response.status_code} - {response.json()}")

if __name__ == "__main__":
    print("=== Pruebas API Blacklist Service ===")
    test_health()
    
    # Obtener token
    token = get_token()
    if token:
        print(f"Token obtenido: {token[:50]}...")
        test_add_email(token)
        test_check_email(token)
    else:
        print("Error obteniendo token")