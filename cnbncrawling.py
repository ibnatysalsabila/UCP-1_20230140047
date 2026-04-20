import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import os
import time
from pymongo import MongoClient

# 1. KONEKSI MONGODB ATLAS
MONGO_URI = 'mongodb+srv://ibnatys444_db_user:Coldplayers06@cluster0.mkjqo4f.mongodb.net/'

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client['UCP1_Cloud']
    collection = db['CNBC_Crawling']
    client.admin.command('ping')
    print("✅ Berhasil terhubung ke MongoDB Atlas")
except Exception as e:
    print(f"❌ Gagal koneksi ke MongoDB: {e}")

def crawl_cnbc_sustainability():
    # Menggunakan kanal News secara langsung (lebih stabil dibanding halaman Search)
    url = "https://www.cnbcindonesia.com/news"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36'
    }

    print(f"🔍 Mengambil berita terbaru dari CNBC Indonesia...")
    
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Di kanal News, berita berada dalam tag <article>
        articles = soup.find_all('article')
        data_list = []

        for article in articles:
            if len(data_list) >= 5: break # Ambil 5 berita saja
            
            try:
                link_tag = article.find('a')
                title_tag = article.find('h2')
                
                if not link_tag or not title_tag: continue
                
                link = link_tag['href']
                title = title_tag.text.strip()
                
                # Kita hanya ambil berita yang relevan (mengandung kata kunci sustainability/lingkungan/energi)
                # Jika ingin ambil semua berita news terbaru, hapus filter 'if' di bawah ini
                keywords = ['sustainability', 'lingkungan', 'energi', 'iklim', 'hijau', 'emisi', 'listrik']
                is_relevant = any(key in title.lower() or key in link.lower() for key in keywords)
                
                # Masuk ke Detail
                detail_res = requests.get(link, headers=headers)
                detail_soup = BeautifulSoup(detail_res.text, 'html.parser')
                
                date = detail_soup.find('div', class_='date').text.strip() if detail_soup.find('div', class_='date') else "N/A"
                author = detail_soup.find('div', class_='author').text.strip() if detail_soup.find('div', class_='author') else "Anonim"
                
                # Isi Berita
                content_div = detail_soup.find('div', class_='detail_text')
                content = " ".join([p.text for p in content_div.find_all("p")]) if content_div else ""
                
                # Thumbnail
                img_tag = article.find('img')
                thumbnail = img_tag['src'] if img_tag else ""

                data_list.append({
                    'url': link,
                    'judul': title,
                    'tanggal_publish': date,
                    'author': author,
                    'tag_kategori': "Sustainability",
                    'isi_berita': content,
                    'thumbnail': thumbnail,
                    'scraped_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                print(f"   📄 Berhasil: {title[:50]}...")
                time.sleep(1) # Jeda sopan

            except:
                continue

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    crawl_cnbc_sustainability()