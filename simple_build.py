import os
import sys
from PyInstaller.__main__ import run

# Define the PyInstaller arguments using our spec file
pyinstaller_args = [
    '--clean',
    'StoreManagementSystem.spec'
]

print("Building executable with spec file:")
print("pyinstaller --clean StoreManagementSystem.spec")

# Run PyInstaller
try:
    run(pyinstaller_args)
    print("\nExecutable built successfully!")
    
    # Check the size of the executable
    if os.path.exists('dist/StoreMaintenance.exe'):
        size = os.path.getsize('dist/StoreMaintenance.exe')
        size_mb = size / (1024 * 1024)
        print(f"Executable size: {size_mb:.2f} MB")
        
        if 100 <= size_mb <= 150:
            print("Executable size is within the target range (100-150 MB)")
        elif size_mb < 100:
            print("Executable size is smaller than the target range")
        else:
            print("Executable size is larger than the target range")
    else:
        print("Executable not found!")
        
except Exception as e:
    print(f"Error building executable: {e}")
    sys.exit(1)