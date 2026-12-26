"""
Build script to package the AWS Lambda function and its dependencies into a zip deployment archive.
"""
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BUILD_DIR = BASE_DIR / "build"
ZIP_PATH = BASE_DIR / "lambda_deployment.zip"

def safe_rmtree(path: Path):
    if not path.exists():
        return
    for root, dirs, files in os.walk(path, topdown=False):
        for f in files:
            p = Path(root) / f
            try:
                p.chmod(0o777)
                p.unlink()
            except Exception:
                pass
        for d in dirs:
            p = Path(root) / d
            try:
                p.rmdir()
            except Exception:
                pass
    try:
        path.rmdir()
    except Exception:
        pass

def build():
    print(f"Building Lambda deployment package...")
    
    # Clean previous build artifacts
    safe_rmtree(BUILD_DIR)
    if ZIP_PATH.exists():
        try:
            ZIP_PATH.unlink()
        except Exception:
            pass
        
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    # Install dependencies into build directory
    req_file = BASE_DIR / "requirements.txt"
    print(f"Installing dependencies from {req_file.name}...")
    subprocess.run(
        ["pip", "install", "-r", str(req_file), "--target", str(BUILD_DIR)],
        check=True
    )

    # Copy lambda_function.py
    shutil.copy2(BASE_DIR / "lambda_function.py", BUILD_DIR / "lambda_function.py")

    # Create zip archive
    print(f"Creating zip archive at {ZIP_PATH}...")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(BUILD_DIR):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(BUILD_DIR)
                zf.write(file_path, arcname)

    zip_size_kb = round(ZIP_PATH.stat().st_size / 1024, 2)
    print(f"Package successfully created: {ZIP_PATH} ({zip_size_kb} KB)")
    
    # Cleanup build dir
    safe_rmtree(BUILD_DIR)
    print("Done!")

if __name__ == "__main__":
    build()
