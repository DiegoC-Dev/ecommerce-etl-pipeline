import requests
import json
import os

BASE_URL = "https://mnpwhdbcsk.us-east-2.awsapprunner.com"
API_KEY = " 8yBO1wKiiIbcBT0".strip()
ENDPOINTS = {"products": "/api/products", "purchases": "/api/purchases"}
OUTPUT_DIR = "raw_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch_data(endpoint, api_key):
    print(f"Extrayendo datos de '{endpoint}'...")
    try:
        headers = {"x-api-key": api_key}
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        response.raise_for_status()
        print(f"Datos de '{endpoint}' extraídos correctamente.")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error al extraer datos de '{endpoint}': {e}")
        if e.response is not None:
            print(f"Respuesta del servidor: {e.response.status_code} - {e.response.text}")
        return None

def save_data_to_json(data, filename):
    filepath = os.path.join(OUTPUT_DIR, filename)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Datos guardados exitosamente en '{filepath}'")
    except IOError as e:
        print(f"Error al guardar el archivo '{filepath}': {e}")

if __name__ == "__main__":
    if not API_KEY or API_KEY == "PEGA_AQUÍ_TU_API_KEY":
        print("Error: La API_KEY no ha sido configurada en el script.")
    else:
        print("Iniciando extracción de datos...")
        for name, endpoint in ENDPOINTS.items():
            extracted_data = fetch_data(endpoint, API_KEY)
            if extracted_data:
                save_data_to_json(extracted_data, f"{name}.json")
        print("Extracción finalizada.")
