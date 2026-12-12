import os
import sys
import django
import concurrent.futures
import time

sys.path.append('C:\\Proyectos\\Aparcados\\carcan_books')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'carcanbooks.settings')
django.setup()

from libros.services.Novelarrow.scrap import scrap_libro_details, scrap_capitulo
from libros.services.toEbook import crear_ebook

def download_chapter(cap):
    url = cap['href']
    try:
        content = scrap_capitulo(url)
        # Content is the HTML string
        return (cap['title'], content)
    except Exception as e:
        print(f"Error descargando {url}: {e}")
        return None

def main():
    novel_url = 'https://novelarrow.com/novel/a-knight-who-eternally-regresses'
    print(f"Fetching details for {novel_url}...")
    details = scrap_libro_details(novel_url)
    titulo = details.get('titulo', 'A Knight Who Eternally Regresses')
    portada_url = details.get('portada', '')
    capitulos_info = details.get('capitulos', [])
    
    print(f"Title: {titulo}")
    print(f"Total chapters found: {len(capitulos_info)}")
    
    # Descargamos los primeros 970 (o todos)
    print("Iniciando descarga en paralelo de capitulos...")
    
    results = [None] * len(capitulos_info)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_cap = {executor.submit(download_chapter, cap): i for i, cap in enumerate(capitulos_info)}
        
        for future in concurrent.futures.as_completed(future_to_cap):
            idx = future_to_cap[future]
            try:
                res = future.result()
                results[idx] = res
            except Exception as exc:
                print(f'El capitulo {idx} genero una excepcion: {exc}')
                
    # Extraemos solo el HTML para crear_ebook, y mantenemos el orden
    # res = (title, html)
    final_caps = []
    for r in results:
        if r is not None and r[1]:
            # Add a title header to the HTML if we want, or just pass the html.
            html = f"<h2>{r[0]}</h2>\n{r[1]}"
            final_caps.append(html)
            
    print(f"Descargados {len(final_caps)} capitulos. Creando EPUB...")
    
    # Crear EPUB
    epub_bytes = crear_ebook(titulo, final_caps, portada_url)
    
    epub_path = os.path.join(r"C:\Users\carca\Desktop", "A Knight Who Eternally Regresses.epub")
    with open(epub_path, "wb") as f:
        f.write(epub_bytes)
        
    print(f"EPUB creado exitosamente en {epub_path}")

if __name__ == '__main__':
    main()
