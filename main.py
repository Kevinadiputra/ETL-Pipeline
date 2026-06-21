import sys
import os
import logging
from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import save_to_csv, save_to_google_sheets

# Konfigurasi logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def main():
    try:
        # Tahap 1: Ekstraksi Data (Extract)
        print("[INFO] Extracting data...")
        df_raw = extract_data()
        
        # Tahap 2: Transformasi Data (Transform)
        print("[INFO] Transforming data...")
        df_transformed = transform_data(df_raw)
        
        # Tahap 3: Memuat Data (Load)
        print("[INFO] Loading data...")
        
        # Simpan ke file CSV
        save_to_csv(df_transformed, "products.csv")
        save_to_csv(df_transformed, "product.csv")
        
        # Simpan ke Google Sheets
        spreadsheet_id = os.environ.get("GOOGLE_SPREADSHEET_ID") or "1OsVjlGFLeGxOvtRlhR9LFWAhakCQwWB7Xfwz2Jl7jEY"
        
        if spreadsheet_id:
            try:
                save_to_google_sheets(df_transformed, spreadsheet_id)
            except Exception as sheet_err:
                print(f"[WARNING] Google Sheets upload failed: {sheet_err}")
                print("[INFO] Pastikan file google-sheets-api.json valid dan spreadsheet telah dibagikan ke email service account.")
        else:
            print("[INFO] ID Spreadsheet tidak dikonfigurasi. Lewati unggah Google Sheets.")
            
        print("[INFO] ETL completed successfully")
        
    except Exception as e:
        print(f"[ERROR] ETL process failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
