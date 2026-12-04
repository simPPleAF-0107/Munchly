"""Fix the corrupted docstring in onboarding.py"""
path = r"d:\Projects\Munchly\backend\app\schemas\onboarding.py"

with open(path, "r") as f:
    lines = f.readlines()

# Line 61 (0-indexed: 60) has the corrupted docstring
for i, line in enumerate(lines):
    if "Full onboarding payload" in line:
        lines[i] = '    """Full onboarding payload - submitted as a single request."""\n'
        print(f"Fixed line {i+1}: {lines[i].strip()}")
        break

with open(path, "w") as f:
    f.writelines(lines)

print("Done")
