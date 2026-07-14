import os
import subprocess
import sys

def build():
    print("Derleme (Build) süreci başlatılıyor...")
    print("Bu işlem bilgisayarınızın hızına göre birkaç dakika sürebilir. Lütfen bekleyin...")
    
    # Gerekli PyInstaller parametreleri
    # --noconfirm: Var olan dist klasörünün üzerine yazar
    # --onefile: Tek bir .exe dosyası üretir
    # --windowed: Terminal penceresini gizler (sadece GUI görünür)
    # --collect-all: İçinde statik JSON/veri dosyası barındıran kütüphaneleri zorla dahil eder
    
    command = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--collect-all", "geonamescache",
        "--collect-all", "curl_cffi",
        "--hidden-import", "PyQt6",
        "--hidden-import", "win32com",
        "--hidden-import", "bs4",
        "--name", "nSpell",
        "main.py"
    ]
    
    print("Çalıştırılan Komut:", " ".join(command))
    
    try:
        # Komutu çalıştır
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("\n" + "="*50)
            print("✅ DERLEME BAŞARILI!")
            print("Exe dosyanızı 'dist' klasörünün içinde bulabilirsiniz: dist/nSpell.exe")
            print("="*50)
        else:
            print("\n" + "="*50)
            print("❌ DERLEME SIRASINDA BİR HATA OLUŞTU:")
            print(result.stderr)
            print("="*50)
            
    except FileNotFoundError:
        print("\nPyInstaller bulunamadı! Yüklemek için şu komutu çalıştırın:")
        print("pip install pyinstaller")

if __name__ == "__main__":
    build()
