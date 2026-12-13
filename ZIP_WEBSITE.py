"""
Script pembuatan file ZIP distribusi website Food Price Intelligence System.
Mengemas seluruh source code (kecuali venv, node_modules, __pycache__, .env, *.db)
ke dalam satu file ZIP siap distribusi / pengumpulan skripsi.
"""
import os
import zipfile
from datetime import datetime

# Folder root project
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_NAME = "Food_Price_Intelligence_JawaTimur"
TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M")
ZIP_NAME = f"{PROJECT_NAME}_{TIMESTAMP}.zip"
ZIP_PATH = os.path.join(ROOT_DIR, ZIP_NAME)

# Folder dan file yang DIKECUALIKAN (tidak dimasukkan ke ZIP)
EXCLUDE_DIRS = {
    "venv", ".venv", "env",
    "node_modules",
    "__pycache__", ".mypy_cache", ".pytest_cache",
    ".git", ".svn", ".hg",
    "dist", "build", ".next",
    ".idea", ".vscode",
}

EXCLUDE_EXTS = {
    ".pyc", ".pyo", ".pyd",
    ".db", ".sqlite", ".sqlite3",
    ".log", ".tmp", ".temp",
    ".DS_Store",
}

EXCLUDE_FILES = {
    ".env",  # Jangan kirim file .env (berisi secret key)
    "food_price.db",
    "ZIP_WEBSITE.py",  # Script ini sendiri
    ZIP_NAME,
}


def should_exclude(path: str, name: str, is_dir: bool) -> bool:
    if is_dir:
        return name in EXCLUDE_DIRS
    if name in EXCLUDE_FILES:
        return True
    _, ext = os.path.splitext(name)
    return ext.lower() in EXCLUDE_EXTS


def create_zip():
    print("=" * 65)
    print("  MEMBUAT FILE ZIP: Food Price Intelligence System Jawa Timur")
    print("=" * 65)
    print(f"  Sumber  : {ROOT_DIR}")
    print(f"  Output  : {ZIP_PATH}")
    print()

    total_files = 0
    total_size = 0

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for dirpath, dirnames, filenames in os.walk(ROOT_DIR):
            # Filter folder yang dikecualikan (in-place agar os.walk tidak masuk ke dalamnya)
            dirnames[:] = [
                d for d in dirnames
                if not should_exclude(dirpath, d, is_dir=True)
            ]

            for filename in filenames:
                if should_exclude(dirpath, filename, is_dir=False):
                    continue

                full_path = os.path.join(dirpath, filename)

                # Path di dalam ZIP relatif terhadap ROOT_DIR
                rel_path = os.path.relpath(full_path, ROOT_DIR)
                arcname = os.path.join(PROJECT_NAME, rel_path)

                try:
                    zf.write(full_path, arcname)
                    fsize = os.path.getsize(full_path)
                    total_size += fsize
                    total_files += 1
                    print(f"  + {rel_path}")
                except Exception as e:
                    print(f"  ! Gagal: {rel_path} — {e}")

    zip_size = os.path.getsize(ZIP_PATH)
    print()
    print("=" * 65)
    print(f"  ✅ ZIP berhasil dibuat!")
    print(f"  Jumlah File  : {total_files:,} file")
    print(f"  Ukuran Asli  : {total_size / 1024 / 1024:.1f} MB")
    print(f"  Ukuran ZIP   : {zip_size / 1024 / 1024:.1f} MB")
    print(f"  Lokasi       : {ZIP_PATH}")
    print("=" * 65)
    return ZIP_PATH


if __name__ == "__main__":
    create_zip()
