import os
import sys
import django

sys.path.append('C:\\Proyectos\\Aparcados\\carcan_books')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'carcanbooks.settings')
django.setup()

from libros.services.Novelarrow.scrap import scrap_libro_details

url = 'https://novelarrow.com/novel/a-knight-who-eternally-regresses'
try:
    details = scrap_libro_details(url)
    print(f"Title: {details.get('titulo')}")
    print(f"Chapters: {len(details.get('capitulos', []))}")
except Exception as e:
    print(f"Error: {e}")
