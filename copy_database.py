import shutil
import os

# Source: instance folder database
source = 'instance/cellphone_plans.db'

# Destination: root folder
destination = 'cellphone_plans.db'

# Check if source exists
if not os.path.exists(source):
    print("❌ ERROR: instance/cellphone_plans.db not found!")
    print("\nChecking for database files...")
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.db'):
                print(f"   Found: {os.path.join(root, file)}")
    exit(1)

# Copy the database
try:
    shutil.copy2(source, destination)
    print("✅ SUCCESS!")
    print(f"   Copied: {source}")
    print(f"   To: {destination}")
    print("\nNow you can:")
    print("1. Right-click 'cellphone_plans.db' in VS Code")
    print("2. Select 'Open Database'")
    print("3. See all 10 tables!")
except Exception as e:
    print(f"❌ ERROR: {e}")