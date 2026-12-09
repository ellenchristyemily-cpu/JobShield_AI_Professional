JOBSHIELD AI – ADVANCED COMMUNITY EDITION
========================================

WHAT IS INCLUDED
----------------
- Preserved existing user authentication, admin dashboard, history, job comparison,
  safety guide, ML model, rule-based detector and training dataset.
- Multi-format text extraction: TXT, MD, PDF, DOCX, XLSX, XLS (optional xlrd), CSV.
- Image OCR integration through Pillow + pytesseract + the Tesseract system binary.
- Optional local audio/video transcription through Whisper + FFmpeg.
- Unified extracted-text screening using the existing rule detector and ML model.
- Public URL syntax/domain screening with private/internal IP and hostname blocking.
- CSV bulk screening and downloadable JSON/CSV reports.
- Built-in job safety assistant (rule-based; not a generative chatbot).

WINDOWS SETUP (PowerShell)
--------------------------
1. Extract this ZIP.
2. Open PowerShell in the JobShield_AI_Professional folder.
3. Create a virtual environment:

   py -m venv venv
   .\venv\Scripts\Activate.ps1

4. Install required Python packages:

   python -m pip install --upgrade pip
   pip install -r requirements.txt

5. Configure admin credentials:
   - Copy .streamlit\secrets.toml.example to .streamlit\secrets.toml
   - Set your own admin_email and admin_password.
   - Never publish secrets.toml.

6. Run:

   streamlit run app.py

OPTIONAL IMAGE OCR
------------------
- Install the Tesseract OCR application for Windows.
- Ensure tesseract.exe is on PATH (or configure pytesseract.pytesseract.tesseract_cmd).
- Python dependencies Pillow and pytesseract are in requirements.txt.

OPTIONAL AUDIO/VIDEO TRANSCRIPTION
----------------------------------
- Install FFmpeg and make it available on PATH.
- Install Whisper separately: pip install openai-whisper
- Downloaded Whisper model weights require disk space and the first run may download weights.
- In Upload & File Analysis, enable local transcription.
- Video frame visual understanding is not included; this optional feature transcribes audio only.

GOOGLE DRIVE / GMAIL / GOOGLE DOCS
----------------------------------
These integrations are not activated in this free local build. They require a Google Cloud
project, OAuth consent configuration, API enablement and user authorization. Do not ask
users to provide Google passwords. Publicly accessible content can be downloaded separately
and uploaded to this app where permitted.

IMPORTANT LIMITATIONS
---------------------
- The URL scanner performs conservative URL/domain checks. It does not establish domain age,
  malware status, certificate reputation or company legitimacy. Redirects are not followed.
- The safety assistant is rule-based, not a general-purpose generative AI model.
- OCR and transcription depend on optional system software and may not work until configured.
- Image analysis extracts text; it does not identify forged logos or visually authenticate
  an offer letter. Video processing transcribes speech; it does not perform full visual scene
  analysis.
- Company/MCA/GST verification APIs, global threat intelligence, SMS, email delivery,
  public API hosting, mobile apps and cloud sync require separate services/credentials and
  are not represented as implemented in this offline-first edition.
- ML probability is a model estimate, not a calibrated guarantee. Rule scores are heuristic.
  A low score does not prove that a job is genuine; a high score is not proof of fraud.
- Uploaded files are processed in memory by the upload module. Do not upload sensitive
  identity documents unless you understand the local system's storage and privacy settings.

DATA & PRIVACY
--------------
The ZIP excludes local SQLite databases, virtual environments, Python cache files and real
secrets. On first run the existing auth/history modules create fresh local databases. If you
need to preserve existing user accounts/history from your original installation, back up and
copy its database/users.db and database/history.db into the new project's database folder.
The trained model and training dataset from the original project are retained.

TESTING
-------
Run: python -m unittest discover -s tests -v
Run syntax check: python -m compileall -q app.py modules tests
