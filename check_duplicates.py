import pandas as pd
import os

# Define la ruta al archivo CSV procesado
PROCESSED_DATA_DIR = "processed_data"
PRODUCTS_FILE = os.path.join(PROCESSED_DATA_DIR, "products.csv")

def main():
    """
    Lee el archivo de productos procesado y verifica si existen
    IDs duplicados en la columna 'id'.
    """
    print(f"Verificando duplicados en '{PRODUCTS_FILE}'...")

    if not os.path.exists(PRODUCTS_FILE):
        print(f"Error: El archivo '{PRODUCTS_FILE}' no existe.")
        print("Por favor, ejecuta primero el script 'transform.py' para generarlo.")
        return

    try:
        df = pd.read_csv(PRODUCTS_FILE)
        
        # Busca todas las filas que tienen un 'id' que aparece más de una vez
        # keep=False marca TODAS las ocurrencias de un duplicado
        duplicates = df[df.duplicated(subset=['id'], keep=False)]
        
        if not duplicates.empty:
            print(f"\n¡ALERTA! Se encontraron {len(duplicates)} filas con IDs duplicados.")
            print("Esto no debería ocurrir si 'transform.py' funcionó correctamente.")
            print("Aquí hay una muestra de los duplicados encontrados:")
            # Muestra los duplicados ordenados por 'id' para que sean fáciles de comparar
            print(duplicates.sort_values(by='id').head(10))
        else:
            print("\n¡ÉXITO! No se encontraron IDs duplicados en la columna 'id'.")
            print("La calidad de los datos es correcta en este aspecto.")
            
    except Exception as e:
        print(f"Ocurrió un error al procesar el archivo: {e}")

if __name__ == "__main__":
    main()
