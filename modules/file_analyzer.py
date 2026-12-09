"""Safe, optional-dependency file extraction for JobShield AI.

This module extracts text only. It never executes uploaded files or macros.
"""
from __future__ import annotations
import csv, io, os, zipfile
from pathlib import Path
from typing import Any

MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_TEXT_CHARS = 1_000_000
ALLOWED_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx', '.xlsx', '.xls', '.csv', '.png', '.jpg', '.jpeg', '.webp', '.bmp', '.mp3', '.wav', '.m4a', '.mp4', '.mov', '.avi', '.mkv'}

class FileAnalysisError(ValueError):
    pass

def _limit(text: str) -> str:
    text = text.replace('\x00', '')
    if len(text) > MAX_TEXT_CHARS:
        text = text[:MAX_TEXT_CHARS] + '\n[Text truncated at safety limit.]'
    return text.strip()

def extract_text(filename: str, data: bytes, *, enable_ocr: bool = True, enable_transcription: bool = False) -> dict[str, Any]:
    name = Path(filename or 'upload').name
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise FileAnalysisError(f'Unsupported file type: {ext or "(no extension)"}')
    if not data:
        raise FileAnalysisError('The uploaded file is empty.')
    if len(data) > MAX_FILE_BYTES:
        raise FileAnalysisError('File exceeds the 25 MB upload limit.')
    text, method, notes = '', 'text extraction', []
    try:
        if ext in {'.txt', '.md'}:
            text = data.decode('utf-8-sig', errors='replace')
        elif ext == '.pdf':
            import fitz
            doc = fitz.open(stream=data, filetype='pdf')
            if doc.page_count > 150:
                raise FileAnalysisError('PDF exceeds the 150-page limit.')
            text = '\n'.join(page.get_text('text') for page in doc)
            method = 'PyMuPDF PDF text extraction'
            if not text.strip(): notes.append('No embedded text found; scanned PDF OCR is not yet automatic.')
        elif ext == '.docx':
            from docx import Document
            doc = Document(io.BytesIO(data))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                parts.extend(' | '.join(cell.text for cell in row.cells) for row in table.rows)
            text, method = '\n'.join(parts), 'python-docx'
        elif ext in {'.xlsx', '.xls'}:
            if ext == '.xls':
                import pandas as pd
                frames = pd.read_excel(io.BytesIO(data), sheet_name=None)
            else:
                import openpyxl
                wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
                frames = {ws.title: list(ws.iter_rows(values_only=True)) for ws in wb.worksheets}
            chunks=[]
            for sheet, rows in frames.items():
                chunks.append(f'[{sheet}]')
                if hasattr(rows, 'to_string'): chunks.append(rows.to_string(index=False))
                else: chunks.extend(' | '.join('' if v is None else str(v) for v in row) for row in rows)
            text, method = '\n'.join(chunks), 'spreadsheet extraction'
        elif ext == '.csv':
            decoded=data.decode('utf-8-sig', errors='replace')
            text='\n'.join(' | '.join(row) for row in csv.reader(io.StringIO(decoded)))
            method='CSV parser'
        elif ext in {'.png','.jpg','.jpeg','.webp','.bmp'}:
            if not enable_ocr: notes.append('OCR disabled by configuration.')
            else:
                try:
                    from PIL import Image
                    import pytesseract
                    image=Image.open(io.BytesIO(data))
                    text=pytesseract.image_to_string(image)
                    method='Tesseract OCR'
                except ImportError:
                    notes.append('Install Pillow and pytesseract, plus the Tesseract system application, to enable image OCR.')
                except Exception as e:
                    notes.append(f'OCR could not process this image: {e}')
        elif ext in {'.mp3','.wav','.m4a','.mp4','.mov','.avi','.mkv'}:
            if not enable_transcription:
                notes.append('Audio/video detected. Enable optional Whisper transcription to extract spoken content.')
            else:
                try:
                    import whisper
                    import tempfile
                    suffix=ext
                    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                        tmp.write(data); temp_path=tmp.name
                    try:
                        result=whisper.load_model(os.getenv('JOBSHIELD_WHISPER_MODEL','base')).transcribe(temp_path)
                        text=result.get('text',''); method='OpenAI Whisper local transcription'
                    finally:
                        os.unlink(temp_path)
                except ImportError:
                    notes.append('Whisper is not installed. Install the optional open-source whisper package and FFmpeg.')
                except Exception as e:
                    notes.append(f'Transcription failed: {e}')
    except FileAnalysisError:
        raise
    except Exception as e:
        raise FileAnalysisError(f'Could not read {name}: {e}') from e
    text=_limit(text)
    if not text and not notes: notes.append('No readable text was extracted from this file.')
    return {'filename':name,'extension':ext,'text':text,'method':method,'notes':notes,'bytes':len(data)}
