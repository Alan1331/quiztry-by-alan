# Quiztry - Quiz Web App (Pengembangan kecerdasan buatan dalam Python)

**🌐 Live Demo:** [https://alan1331.pythonanywhere.com/](https://alan1331.pythonanywhere.com/)

Ringkasan singkat: Aplikasi web kuis `Quiztry` dibuat dengan Flask. Fitur utama:
- Registrasi / Login (SQLite + Flask-Login)
- Kuis topik: Pengembangan kecerdasan buatan dalam Python
- Papan peringkat yang menyimpan skor kumulatif
- Widget prakiraan cuaca 3-hari (OpenWeatherMap)

Langkah cepat menjalankan di lokal:

1. Buat virtual environment dan aktifkan (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
2. Install deps:
```powershell
pip install -r requirements.txt
```
3. Buat file `.env` seperti contoh dan isi `OPENWEATHER_API_KEY`.
4. Jalankan aplikasi:
```powershell
python app.py
```

Lalu buka `http://127.0.0.1:5000` di browser.

## Deployment

Website ini sudah di-hosting di PythonAnywhere:
- **URL:** https://alan1331.pythonanywhere.com/
- **Developer:** Syekh Maulana "Alan" Wijaya