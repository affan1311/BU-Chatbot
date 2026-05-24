from utils.rag_engine import RAGEngine
from pathlib import Path
import os

r = RAGEngine(collection_name='bahria_university_docs', persist_directory='./chroma_data')
p = Path('data/pdfs/7a3d5c1f-e823-459d-ad80-aa68bd41cbd1.pdf')
print('PDF exists:', p.exists())
stats = r.ingest_pdf(str(p))
print('ingest total_chunks:', stats.get('total_chunks'))
md = Path('data/markdowns') / (p.stem + '.md')
print('markdown exists:', md.exists(), md)
print('md size:', md.stat().st_size if md.exists() else 'n/a')
if md.exists():
    with open(md, 'r', encoding='utf-8') as f:
        txt = f.read(2000)
    print('\n--- first 2000 chars of markdown ---\n')
    print(txt)
