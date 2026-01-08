# cleanup.py - Clean up and reset the system
import os
import shutil
from pathlib import Path

def main():
    print("🧹 Cleaning up booking system")
    print("="*50)
    
    base_dir = Path(__file__).parent
    
    # Files to remove
    files_to_remove = [
        "tutoring.db",
        "tutoring.db.backup",
        "*.pyc",
        "__pycache__",
        "app/__pycache__",
        "app/db/__pycache__",
        "app/api/__pycache__",
        "app/api/endpoints/__pycache__",
        "app/services/__pycache__",
        "app/schemas/__pycache__",
    ]
    
    print("Cleaning up...")
    
    # Remove database file
    db_path = base_dir / "tutoring.db"
    if db_path.exists():
        db_path.unlink()
        print("✅ Removed database file")
    
    # Remove __pycache__ directories
    for root, dirs, files in os.walk(base_dir):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                dir_path = Path(root) / dir_name
                shutil.rmtree(dir_path, ignore_errors=True)
                print(f"✅ Removed {dir_path.relative_to(base_dir)}")
    
    # Remove .pyc files
    for root, dirs, files in os.walk(base_dir):
        for file_name in files:
            if file_name.endswith(".pyc"):
                file_path = Path(root) / file_name
                file_path.unlink()
                print(f"✅ Removed {file_path.relative_to(base_dir)}")
    
    print("\n" + "="*50)
    print("Cleanup complete!")
    print("\nNext steps:")
    print("1. Create fresh test data: python create_test_data.py")
    print("2. Start server: python start_server.py")
    print("3. Test: python quick_test.py")

if __name__ == "__main__":
    main()