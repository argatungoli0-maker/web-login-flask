# Web Login Flask

Aplikasi web dengan sistem akun dan daftar tugas, dibuat dengan Flask dan SQLite.

**Demo:** https://arga123.pythonanywhere.com

## Fitur
- Daftar akun dan login
- Reset kata sandi lewat token berbatas waktu (15 menit)
- Sandi disimpan dalam bentuk hash
- Dashboard daftar tugas: tambah, tandai selesai, hapus
- Setiap pengguna hanya melihat tugasnya sendiri

## Teknologi
- Python, Flask
- SQLite
- HTML dan CSS
- Dideploy di PythonAnywhere

## Cara menjalankan di komputer
1. `pip install -r requirements.txt`
2. `python app.py`
3. Buka http://127.0.0.1:5000

## Catatan
Link reset sandi masih ditampilkan di terminal (belum ada pengiriman email).
