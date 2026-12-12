import sys
import os
import time
import concurrent.futures

sys.path.append('C:\\Proyectos\\Aparcados\\carcan_books')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'carcanbooks.settings')
import django
django.setup()

from libros.services.Novelarrow.scrap import scrap_libro_details, scrap_capitulo
from libros.services.toEbook import crear_ebook

print("Fetching details...")
details = scrap_libro_details('https://novelarrow.com/novel/eternally-regressing-knight')
capitulos = details['capitulos']
titulo = details['titulo']
foto = details['foto']

print(f"Title: {titulo}")
print(f"Chapters to download: {len(capitulos)}")

# To keep the order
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

output_path = r"C:\Users\carca\Desktop\Eternally_Regressing_Knight.epub"
with open(output_path, "wb") as f:
    f.write(epub_content)

print(f"Done! Saved to {output_path}")
