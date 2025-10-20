import pandas as pd
import os
from sqlalchemy import create_engine, text

DB_USER = "diego"
DB_PASSWORD = "asdfm432ds"
DB_HOST = "dw-prueba-tecnica.cgvao8iy8gm7.us-east-1.rds.amazonaws.com"
DB_PORT = "5432"
DB_NAME = "ecommerce_dw"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

PROCESSED_DATA_DIR = "processed_data"
PRODUCTS_FILE = os.path.join(PROCESSED_DATA_DIR, "products.csv")
PURCHASES_FILE = os.path.join(PROCESSED_DATA_DIR, "purchases.csv")
PURCHASE_PRODUCTS_FILE = os.path.join(PROCESSED_DATA_DIR, "purchase_products.csv")

def main():
    """
    Función principal que limpia y carga los datos en la base de datos
    de forma atómica y segura.
    """
    print("Iniciando fase de carga (modo robusto autolimpiable)...")
    
    try:
        engine = create_engine(DATABASE_URL)
        
        # Usamos una conexión explícita para manejar transacciones
        with engine.connect() as connection:
            print("Conexión a la base de datos establecida exitosamente.")
            
            # --- PASO 1: LIMPIEZA DE TABLAS ---
            # Borramos los datos en el orden inverso a las dependencias.
            print("Limpiando tablas de destino antes de la carga...")
            connection.execute(text("DELETE FROM purchase_products;"))
            connection.execute(text("DELETE FROM purchases;"))
            connection.execute(text("DELETE FROM products;"))
            # Confirmamos la transacción de borrado
            connection.commit()
            print("Tablas limpiadas exitosamente.")

            # --- PASO 2: CARGA DE DATOS ---
            # Cargamos los datos en el orden correcto de las dependencias.
            tables_to_load = {
                "products": PRODUCTS_FILE,
                "purchases": PURCHASES_FILE,
                "purchase_products": PURCHASE_PRODUCTS_FILE
            }
            
            for table_name, file_path in tables_to_load.items():
                print(f"Cargando datos para la tabla '{table_name}' desde '{file_path}'...")
                if not os.path.exists(file_path):
                    print(f"Advertencia: Archivo no encontrado, saltando tabla: {file_path}")
                    continue

                df = pd.read_csv(file_path)
                # Usamos la conexión existente para la carga
                df.to_sql(table_name, connection, if_exists='append', index=False)
                print(f"Tabla '{table_name}' cargada con {len(df)} registros.")

            # Confirmamos la transacción de carga
            connection.commit()

    except Exception as e:
        print(f"Ocurrió un error durante el proceso de carga: {e}")
        # Si hay un error, la transacción se revierte automáticamente
        return

    print("\n¡ÉXITO! La fase de carga se ha completado correctamente.")

if __name__ == "__main__":
    main()
