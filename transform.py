import pandas as pd
import json
import os

RAW_DATA_DIR = "raw_data"
PROCESSED_DATA_DIR = "processed_data"
PRODUCTS_FILE_IN = os.path.join(RAW_DATA_DIR, "products.json")
PURCHASES_FILE_IN = os.path.join(RAW_DATA_DIR, "purchases.json")
PRODUCTS_FILE_OUT = os.path.join(PROCESSED_DATA_DIR, "products.csv")
PURCHASES_FILE_OUT = os.path.join(PROCESSED_DATA_DIR, "purchases.csv")
PURCHASE_PRODUCTS_FILE_OUT = os.path.join(PROCESSED_DATA_DIR, "purchase_products.csv")

def main():
    print("Iniciando fase de transformación con reasignación de IDs...")
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    try:
        with open(PRODUCTS_FILE_IN, 'r', encoding='utf-8') as f:
            products_json = json.load(f)
        df_products_raw = pd.json_normalize(products_json['data'])
        print(f"Leídos {len(df_products_raw)} registros de productos.")

        df_products = df_products_raw[['id', 'name', 'description', 'price', 'category', 'createdAt']].copy()
        df_products.rename(columns={'createdAt': 'created_at'}, inplace=True)
        df_products['created_at'] = pd.to_datetime(df_products['created_at']).dt.date
        df_products.rename(columns={'id': 'original_id'}, inplace=True)
        df_products.reset_index(inplace=True)
        df_products.rename(columns={'index': 'id'}, inplace=True)
        df_products['id'] = df_products['id'] + 1
        print(f"Generados {len(df_products)} nuevos IDs únicos para productos.")
        
        id_map_df = df_products.drop_duplicates(subset=['original_id'], keep='first')
        id_map = pd.Series(id_map_df.id.values, index=id_map_df.original_id).to_dict()
        print("Mapa de IDs antiguos a nuevos creado.")

        df_products_final = df_products[['id', 'name', 'description', 'price', 'category', 'created_at']]
        df_products_final.to_csv(PRODUCTS_FILE_OUT, index=False)
        print(f"Datos de productos transformados y con IDs únicos guardados en '{PRODUCTS_FILE_OUT}'")
    except Exception as e:
        print(f"Error al procesar productos: {e}.")
        return
    try:
        with open(PURCHASES_FILE_IN, 'r', encoding='utf-8') as f:
            purchases_json = json.load(f)
        df_purchases_raw = pd.json_normalize(purchases_json['data'])
        print(f"Leídos {len(df_purchases_raw)} registros de compras.")

        df_purchases = df_purchases_raw[['id', 'status', 'creditCardType', 'purchaseDate']].copy()
        df_purchases.rename(columns={'creditCardType': 'credit_card_type', 'purchaseDate': 'purchase_date'}, inplace=True)
        df_purchases['purchase_date'] = pd.to_datetime(df_purchases['purchase_date']).dt.date
        df_purchases.to_csv(PURCHASES_FILE_OUT, index=False)
        print(f"Datos de compras transformados guardados en '{PURCHASES_FILE_OUT}'")

        df_pp_raw = df_purchases_raw[['id', 'products']].copy()
        df_pp_exploded = df_pp_raw.explode('products').reset_index(drop=True)
        df_products_normalized = pd.json_normalize(df_pp_exploded['products'])
        df_purchase_products = pd.concat([df_pp_exploded['id'], df_products_normalized['id']], axis=1)
        df_purchase_products.columns = ['purchase_id', 'product_id_original']
        df_purchase_products['product_id'] = df_purchase_products['product_id_original'].map(id_map)
        df_purchase_products.dropna(subset=['product_id'], inplace=True)
        df_purchase_products['product_id'] = df_purchase_products['product_id'].astype(int)
        df_purchase_products_final = df_purchase_products.groupby(['purchase_id', 'product_id']).size().reset_index(name='quantity')
        df_purchase_products_final.to_csv(PURCHASE_PRODUCTS_FILE_OUT, index=False)
        print(f"Datos de purchase_products transformados (con IDs mapeados) guardados en '{PURCHASE_PRODUCTS_FILE_OUT}'")
    except Exception as e:
        print(f"Error al procesar compras: {e}.")
    print("Transformación completada.")

if __name__ == "__main__":
    main()
