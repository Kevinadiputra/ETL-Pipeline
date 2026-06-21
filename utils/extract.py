import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import urllib3
import logging

# Menonaktifkan peringatan SSL karena verifikasi dimatikan
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

def extract_page(page_num, session=None):
    """
    Mengambil data produk fashion dari satu halaman website Fashion Studio.
    
    Args:
        page_num (int): Nomor halaman yang akan di-scrape.
        session (requests.Session, opsional): Objek session untuk reuse koneksi.
        
    Returns:
        list: List berisi dictionary data produk mentah.
    """
    if page_num == 1:
        url = "https://fashion-studio.dicoding.dev"
    else:
        url = f"https://fashion-studio.dicoding.dev/page{page_num}"
        
    if session is None:
        session = requests.Session()
        
    try:
        # Request halaman dengan timeout dan mematikan verifikasi SSL untuk menghindari error lokal
        response = session.get(url, timeout=15, verify=False)
        
        if response.status_code != 200:
            logger.error(f"Gagal memuat halaman {page_num}: Status code {response.status_code}")
            return []
            
        soup = BeautifulSoup(response.content, 'html.parser')
        cards = soup.find_all('div', class_='collection-card')
        
        page_data = []
        timestamp_str = datetime.now().isoformat()
        
        for card in cards:
            try:
                # Title
                title_elem = card.find('h3', class_='product-title')
                title = title_elem.text.strip() if title_elem else None
                
                # Price
                price_elem = card.find(class_='price')
                price = price_elem.text.strip() if price_elem else None
                
                # Rating
                rating_elem = card.find(lambda tag: tag.name == 'p' and 'Rating:' in tag.text)
                rating = rating_elem.text.strip() if rating_elem else None
                
                # Colors
                colors_elem = card.find(lambda tag: tag.name == 'p' and 'Colors' in tag.text)
                colors = colors_elem.text.strip() if colors_elem else None
                
                # Size
                size_elem = card.find(lambda tag: tag.name == 'p' and 'Size:' in tag.text)
                size = size_elem.text.strip() if size_elem else None
                
                # Gender
                gender_elem = card.find(lambda tag: tag.name == 'p' and 'Gender:' in tag.text)
                gender = gender_elem.text.strip() if gender_elem else None
                
                page_data.append({
                    'Title': title,
                    'Price': price,
                    'Rating': rating,
                    'Colors': colors,
                    'Size': size,
                    'Gender': gender,
                    'timestamp': timestamp_str
                })
            except Exception as pe:
                logger.error(f"Error parsing halaman {page_num} pada elemen produk: {pe}")
                
        return page_data
        
    except requests.exceptions.Timeout as te:
        logger.error(f"Request timeout pada halaman {page_num}: {te}")
        raise te
    except requests.exceptions.ConnectionError as ce:
        logger.error(f"Error koneksi pada halaman {page_num}: {ce}")
        raise ce
    except Exception as e:
        logger.error(f"Error umum saat memuat halaman {page_num}: {e}")
        raise e

def extract_data(start_page=1, end_page=50):
    """
    Mengambil data produk dari beberapa halaman katalog.
    
    Args:
        start_page (int): Halaman mulai.
        end_page (int): Halaman selesai.
        
    Returns:
        pd.DataFrame: DataFrame berisi seluruh data mentah hasil scraping.
    """
    all_data = []
    session = requests.Session()
    
    logger.info(f"Memulai ekstraksi data dari halaman {start_page} sampai {end_page}...")
    
    for page in range(start_page, end_page + 1):
        try:
            page_data = extract_page(page, session)
            all_data.extend(page_data)
            logger.info(f"Halaman {page}/{end_page} berhasil di-scrape. Jumlah data sementara: {len(all_data)}")
        except Exception as e:
            logger.error(f"Proses ekstraksi gagal pada halaman {page}: {e}")
            raise e
            
    logger.info(f"Ekstraksi selesai. Total data terkumpul: {len(all_data)}")
    return pd.DataFrame(all_data)
