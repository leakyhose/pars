import json

# End dates (including and after these dates, no rulers)
END_DATES = {
    "ROM": 395,   # Roman Empire ends before 395
    "ROW": 480,   # Western Roman Empire ends before 480
    "BYZ": 1453   # Byzantine Empire ends before 1453
}

# Load all three ruler files
with open('rulers/BYZ.json', 'r', encoding='utf-8') as f:
    byz_data = json.load(f)

with open('rulers/ROM.json', 'r', encoding='utf-8') as f:
    rom_data = json.load(f)

with open('rulers/ROW.json', 'r', encoding='utf-8') as f:
    row_data = json.load(f)

# Create the merged rulers history
merged_rulers = {}

# Iterate through years 2 to 2000
for year in range(2, 2001):
    year_str = str(year)
    rulers_list = []
    
    # Add ROM ruler if before end date and ruler exists
    if year < END_DATES["ROM"]:
        if year_str in rom_data["rulers"] and rom_data["rulers"][year_str] is not None:
            ruler = rom_data["rulers"][year_str]
            rulers_list.append({
                "TAG": "ROM",
                "NAME": ruler.get("name", ""),
                "DYNASTY": ruler.get("dynasty", ""),
                "TITLE": ruler.get("title", "")
            })
    
    # Add ROW ruler if before end date and ruler exists
    if year < END_DATES["ROW"]:
        if year_str in row_data["rulers"] and row_data["rulers"][year_str] is not None:
            ruler = row_data["rulers"][year_str]
            rulers_list.append({
                "TAG": "ROW",
                "NAME": ruler.get("name", ""),
                "DYNASTY": ruler.get("dynasty", ""),
                "TITLE": ruler.get("title", "")
            })
    
    # Add BYZ ruler if before end date and ruler exists
    if year < END_DATES["BYZ"]:
        if year_str in byz_data["rulers"] and byz_data["rulers"][year_str] is not None:
            ruler = byz_data["rulers"][year_str]
            rulers_list.append({
                "TAG": "BYZ",
                "NAME": ruler.get("name", ""),
                "DYNASTY": ruler.get("dynasty", ""),
                "TITLE": ruler.get("title", "")
            })
    
    # Store with integer key
    merged_rulers[year] = rulers_list

# Write the merged rulers to file
with open('rulers/roman_rulers.json', 'w', encoding='utf-8') as f:
    json.dump(merged_rulers, f, indent=2, ensure_ascii=False)

print("Successfully merged rulers into roman_rulers.json")
print(f"Total years: {len(merged_rulers)}")

# Count total rulers across all years
total_rulers = sum(len(rulers) for rulers in merged_rulers.values())
print(f"Total ruler entries: {total_rulers}")

# Verify end dates
print(f"\nVerifying end dates:")
print(f"ROM at 394: {len([r for r in merged_rulers[394] if r['TAG'] == 'ROM'])} rulers")
print(f"ROM at 395: {len([r for r in merged_rulers[395] if r['TAG'] == 'ROM'])} rulers")
print(f"ROW at 479: {len([r for r in merged_rulers[479] if r['TAG'] == 'ROW'])} rulers")
print(f"ROW at 480: {len([r for r in merged_rulers[480] if r['TAG'] == 'ROW'])} rulers")
print(f"BYZ at 1452: {len([r for r in merged_rulers[1452] if r['TAG'] == 'BYZ'])} rulers")
print(f"BYZ at 1453: {len([r for r in merged_rulers[1453] if r['TAG'] == 'BYZ'])} rulers")
