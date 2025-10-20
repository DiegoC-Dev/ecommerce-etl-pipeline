import pandas as pd
import os
from sqlalchemy import create_engine

DB_USER = "diego"
DB_PASSWORD = "dief"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_dw"
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

PROCESSED_DATA_DIR = "processed_data"
PRODUCTS_FILE = os.path.join(PROCESSED_DATA_DIR, "products.csv")
PURCHASES_FILE = os.path.join(PROCESSED_DATA_DIR, "purchases.csv")
PURCHASE_PRODUCTS_FILE = os.path.join(PROCESSED_DATA_DIR, "purchase_products.csv")

def main():
    print("Iniciando fase de carga...")
    try:
        engine = create_engine(DATABASE_URL)
        print("Conexión a la base de datos establecida exitosamente.")
        tables_to_load = {
            "products": PRODUCTS_FILE,
            "purchases": PURCHASES_FILE,
            "purchase_products": PURCHASE_PRODUCTS_FILE
        }
        for table_name, file_path in tables_to_load.items():
            print(f"Cargando datos para la tabla '{table_name}' desde '{file_path}'...")
            if not os.path.exists(file_path):
                print(f"Advertencia: El archivo '{file_path}' no fue encontrado. Saltando esta tabla.")
                continue
            df = pd.read_csv(file_path)
            df.to_sql(table_name, engine, if_exists='append', index=False)
            print(f"Tabla '{table_name}' cargada exitosamente con {len(df)} registros.")
    except Exception as e:
        print(f"Ocurrió un error durante el proceso de carga: {e}")
    print("Fase de carga completada.")

if __name__ == "__main__":
    main()
