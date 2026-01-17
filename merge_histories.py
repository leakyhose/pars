import json

# Load all three country history files
with open('merge/BYZ.json', 'r', encoding='utf-8') as f:
    byz_data = json.load(f)

with open('merge/ROM.json', 'r', encoding='utf-8') as f:
    rom_data = json.load(f)

with open('merge/ROW.json', 'r', encoding='utf-8') as f:
    row_data = json.load(f)

# Create the merged history
merged_history = {}

# Iterate through years 2 to 2000
for year in range(2, 2001):
    year_str = str(year)
    merged_provinces = []
    
    # Collect provinces from BYZ and add OWNER field
    if year_str in byz_data:
        for province in byz_data[year_str]:
            merged_provinces.append({
                "ID": province["ID"],
                "NAME": province["NAME"],
                "OWNER": "BYZ",
                "CONTROL": province["CONTROL"]
            })
    
    # Collect provinces from ROM and add OWNER field
    if year_str in rom_data:
        for province in rom_data[year_str]:
            merged_provinces.append({
                "ID": province["ID"],
                "NAME": province["NAME"],
                "OWNER": "ROM",
                "CONTROL": province["CONTROL"]
            })
    
    # Collect provinces from ROW and add OWNER field
    if year_str in row_data:
        for province in row_data[year_str]:
            merged_provinces.append({
                "ID": province["ID"],
                "NAME": province["NAME"],
                "OWNER": "ROW",
                "CONTROL": province["CONTROL"]
            })
    
    # Store with integer key
    merged_history[year] = merged_provinces

# Write the merged history to file
with open('merge/roman_history.json', 'w', encoding='utf-8') as f:
    json.dump(merged_history, f, indent=2, ensure_ascii=False)

print("Successfully merged country histories into roman_history.json")
print(f"Total years: {len(merged_history)}")

# Count total provinces across all years
total_provinces = sum(len(provinces) for provinces in merged_history.values())
print(f"Total province entries: {total_provinces}")
