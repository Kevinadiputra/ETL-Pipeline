import os
import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build
import logging

logger = logging.getLogger(__name__)

def save_to_csv(df, filepath="products.csv"):
    """
    Menyimpan DataFrame hasil transformasi ke file CSV.
    
    Args:
        df (pd.DataFrame): DataFrame yang akan disimpan.
        filepath (str): Lokasi penyimpanan file CSV.
        
    Returns:
        bool: True jika penyimpanan sukses.
    """
    try:
        df.to_csv(filepath, index=False)
        logger.info(f"Berhasil menyimpan data ke CSV: {filepath}")
        return True
    except Exception as e:
        logger.error(f"Gagal menyimpan data ke CSV: {e}")
        raise e

def save_to_google_sheets(df, spreadsheet_id=None, range_name="Sheet1!A1"):
    """
    Menyimpan DataFrame hasil transformasi ke Google Sheet.
    Kredensial diambil dari file google-sheets-api.json.
    
    Args:
        df (pd.DataFrame): DataFrame yang akan disimpan.
        spreadsheet_id (str, opsional): ID Spreadsheet Google target.
        range_name (str): Sel awal penulisan data.
        
    Returns:
        bool: True jika sukses, False jika di-skip.
    """
    if not spreadsheet_id:
        spreadsheet_id = os.environ.get("GOOGLE_SPREADSHEET_ID")
        if not spreadsheet_id:
            logger.warning("ID Google Spreadsheet tidak ditemukan. Proses upload dilewati.")
            return False
            
    credentials_file = "google-sheets-api.json"
    if not os.path.exists(credentials_file):
        logger.error(f"File kredensial '{credentials_file}' tidak ditemukan.")
        raise FileNotFoundError(f"File kredensial '{credentials_file}' tidak ditemukan.")
        
    try:
        # Menentukan scope untuk akses spreadsheet
        scopes = ['https://www.googleapis.com/auth/spreadsheets']
        
        # Load kredensial service account
        creds = service_account.Credentials.from_service_account_file(
            credentials_file, scopes=scopes
        )
        
        # Membangun service koneksi Google Sheets
        service = build('sheets', 'v4', credentials=creds)
        
        df_copy = df.copy()
        for col in df_copy.columns:
            if pd.api.types.is_datetime64_any_dtype(df_copy[col]):
                df_copy[col] = df_copy[col].dt.strftime('%Y-%m-%d %H:%M:%S')
                
        # Konversi data ke format list of lists (header + isi baris)
        values = [df_copy.columns.tolist()] + df_copy.values.tolist()
        
        body = {
            'values': values
        }
        
        sheet_name = range_name.split('!')[0] if '!' in range_name else 'Sheet1'
        
        # Bersihkan data lama di sheet terlebih dahulu agar tidak bertabrakan
        service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range=sheet_name
        ).execute()
        
        # Tulis data baru
        result = service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='RAW',
            body=body
        ).execute()
        
        logger.info(f"Berhasil menyimpan data ke Google Sheets: {result.get('updatedCells')} sel diperbarui.")
        return True
    except Exception as e:
        logger.error(f"Gagal menyimpan data ke Google Sheets: {e}")
        raise e
