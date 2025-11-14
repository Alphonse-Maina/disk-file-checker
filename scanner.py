import os
from pathlib import Path
from datetime import datetime

# Target file types
FILE_EXTENSIONS = {
    '.doc', '.docx', '.xls', '.xlsx', '.pdf', '.txt',
    '.mp3', '.wav', '.jpg', '.jpeg', '.png', '.gif'
}

# Tracking
error_paths = []
total_checked = 0
errors_found = 0

def is_target_file(filename):
    return Path(filename).suffix.lower() in FILE_EXTENSIONS

def check_file(filepath):
    global total_checked, errors_found
    try:
        ext = Path(filepath).suffix.lower()
        total_checked += 1

        if ext in {'.txt', '.doc', '.docx', '.xls', '.xlsx', '.pdf'}:
            with open(filepath, 'rb') as f:
                f.read(2048)
        elif ext in {'.jpg', '.jpeg', '.png', '.gif'}:
            from PIL import Image
            with Image.open(filepath) as img:
                img.verify()
        elif ext in {'.mp3', '.wav'}:
            import wave
            if ext == '.wav':
                with wave.open(filepath, 'rb') as f:
                    f.readframes(1)
            else:
                from mutagen.mp3 import MP3
                MP3(filepath)
    except Exception as e:
        error_paths.append((filepath, str(e)))
        errors_found += 1

def scan_directory(directory):
    print(f"\n🔍 Starting scan in: {directory}\n")
    for root, dirs, files in os.walk(directory):
        print(f"📁 Checking: {root}")
        for file in files:
            if is_target_file(file):
                full_path = os.path.join(root, file)
                check_file(full_path)
        print(f"✅ Finished: {root}\n")

def save_log():
    if not error_paths:
        return
    log_name = f"scan_errors_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    with open(log_name, 'w', encoding='utf-8') as log:
        log.write(f"Scan completed: {datetime.now()}\n")
        log.write(f"Total files checked: {total_checked}\n")
        log.write(f"Total errors: {errors_found}\n\n")
        log.write("Files with errors:\n")
        for path, err in error_paths:
            log.write(f"{path} => {err}\n")
    print(f"📄 Error log saved to: {log_name}")

if __name__ == "__main__":
    scan_path = input("Enter full path to scan: ").strip()
    if not os.path.exists(scan_path):
        print("❌ Path does not exist.")
        exit()

    scan_directory(scan_path)

    print(f"\n✅ Scan complete!")
    print(f"Total files checked: {total_checked}")
    print(f"Total errors found: {errors_found}")
    if total_checked:
        print(f"Error percentage: {errors_found / total_checked * 100:.2f}%")
    else:
        print("No target files were found.")

    save_log()
    input("\nPress Enter to exit...")
