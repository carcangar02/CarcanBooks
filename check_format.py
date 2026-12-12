import os
import sys
import django

sys.path.append('C:\\Proyectos\\Aparcados\\carcan_books')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'carcanbooks.settings')
django.setup()

from libros.services.Novelarrow.scrap import scrap_libro_details
from libros.services.toEbook import crear_ebook
import inspect

url = 'https://novelarrow.com/novel/a-knight-who-eternally-regresses'
details = scrap_libro_details(url)
caps = details.get('capitulos', [])
if caps:
    print(f"Capitulo format: {caps[0]}")

print("crear_ebook signature:")
print(inspect.signature(crear_ebook))

