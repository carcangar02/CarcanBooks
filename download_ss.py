import sys
import os
import time
import concurrent.futures

# Wait for the previous download to finish
erk_path = r"C:\Users\carca\Desktop\Eternally_Regressing_Knight.epub"
print("Waiting for Eternally Regressing Knight download to finish...")
while not os.path.exists(erk_path):
    time.sleep(15)
print("Previous download finished! Starting Shadow Slave...")
# Wait a little extra just to be safe
time.sleep(5)

sys.path.append('C:\\Proyectos\\Aparcados\\carcan_books')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'carcanbooks.settings')
import django
django.setup()

from libros.services.Novelarrow.scrap import scrap_libro_details, scrap_capitulo
from libros.services.toEbook import crear_ebook

print("Fetching details for Shadow Slave...")
details = scrap_libro_details('https://novelarrow.com/novel/shadow-slave')
all_capitulos = details['capitulos']
titulo = details['titulo'] + " (Cap 3010+)"
foto = details['foto']

# Find chapter 3010
start_index = 0
for i, cap in enumerate(all_capitulos):
    if "3010" in cap['title']:
        start_index = i
        break

capitulos = all_capitulos[start_index:]

print(f"Title: {titulo}")
print(f"Found {len(all_capitulos)} chapters total. Downloading {len(capitulos)} chapters starting from {all_capitulos[start_index]['title']}.")

html_contents = [None] * len(capitulos)

def fetch_chapter(index, url):
    try:
        html = scrap_capitulo(url)
        print(f"Downloaded chapter {index+1}/{len(capitulos)}")
        return index, html
    except Exception as e:
        print(f"Error chapter {index+1}: {e}")
        return index, ""

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    futures = []
    for i, cap in enumerate(capitulos):
        futures.append(executor.submit(fetch_chapter, i, cap['href']))
        
    for future in concurrent.futures.as_completed(futures):
        index, html = future.result()
        html_contents[index] = html or ""

print("Generating EPUB...")
epub_content = crear_ebook(titulo, html_contents, portada_url=foto)

output_path = r"C:\Users\carca\Desktop\Shadow_Slave_3010_Plus.epub"
with open(output_path, "wb") as f:
    f.write(epub_content)

print(f"Done! Saved to {output_path}")
