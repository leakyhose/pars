import re
import json
import unicodedata

def remove_accents(text):
    """Remove accents from text by normalizing to NFD and stripping combining marks"""
    # NFD decomposes characters like 'é' into 'e' + combining acute accent
    # Then we filter out the combining marks (category 'Mn')
    normalized = unicodedata.normalize('NFD', text)
    return ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')

def parse_areas(area_file):
    """Parse area.txt to get area -> province IDs mapping"""
    areas = {}
    with open(area_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove comments
    content = re.sub(r'#.*', '', content)
    
    # Find each area block with proper brace matching
    i = 0
    while i < len(content):
        # Look for pattern like "name_area = {"
        match = re.match(r'\s*(\w+_area)\s*=\s*\{', content[i:])
        if match:
            area_name = match.group(1)
            start = i + match.end() - 1  # Position of opening brace
            
            # Find matching closing brace
            brace_count = 1
            j = start + 1
            while j < len(content) and brace_count > 0:
                if content[j] == '{':
                    brace_count += 1
                elif content[j] == '}':
                    brace_count -= 1
                j += 1
            
            area_content = content[start+1:j-1]
            
            # Remove color = { ... } blocks from the content
            area_content = re.sub(r'color\s*=\s*\{[^}]*\}', '', area_content)
            
            # Extract province IDs (numbers) from the area content
            province_ids = re.findall(r'\b(\d+)\b', area_content)
            province_ids = [int(pid) for pid in province_ids]
            
            if province_ids:  # Only add areas that have provinces
                areas[area_name] = province_ids
            
            i = j
        else:
            i += 1
    
    return areas

def parse_regions(region_file):
    """Parse region.txt to get region -> areas mapping"""
    regions = {}
    with open(region_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove comments
    content = re.sub(r'#.*', '', content)
    
    # Find each region block with proper brace matching
    i = 0
    while i < len(content):
        # Look for pattern like "name_region = {"
        match = re.match(r'\s*(\w+_region)\s*=\s*\{', content[i:])
        if match:
            region_name = match.group(1)
            start = i + match.end() - 1  # Position of opening brace
            
            # Find matching closing brace
            brace_count = 1
            j = start + 1
            while j < len(content) and brace_count > 0:
                if content[j] == '{':
                    brace_count += 1
                elif content[j] == '}':
                    brace_count -= 1
                j += 1
            
            region_content = content[start+1:j-1]
            
            # Now find the areas = { } block within this region
            areas_match = re.search(r'areas\s*=\s*\{([^}]*)\}', region_content)
            if areas_match:
                areas_content = areas_match.group(1)
                area_names = re.findall(r'(\w+_area)', areas_content)
                if area_names:
                    regions[region_name] = area_names
            
            i = j
        else:
            i += 1
    
    return regions

def parse_definition(definition_file):
    """Parse definition.csv to get province ID -> name mapping"""
    provinces = {}
    # Try different encodings - EU4 files are typically in Latin-1 or CP1252
    for encoding in ['cp1252', 'latin-1', 'utf-8']:
        try:
            with open(definition_file, 'r', encoding=encoding) as f:
                for line in f:
                    parts = line.strip().split(';')
                    if len(parts) >= 5:
                        try:
                            province_id = int(parts[0])
                            province_name = parts[4].strip()
                            if province_name and province_name not in ['', 'RNW', 'Lake']:
                                # Remove accents from province name
                                provinces[province_id] = remove_accents(province_name)
                        except (ValueError, IndexError):
                            continue
            print(f"  Successfully read with encoding: {encoding}")
            break
        except UnicodeDecodeError:
            continue
    return provinces

def main():
    # File paths
    area_file = 'geo/area.txt'
    region_file = 'geo/region.txt'
    definition_file = 'geo/definition.csv'
    
    # Parse all files
    print("Parsing areas...")
    areas = parse_areas(area_file)
    print(f"Found {len(areas)} areas")
    
    print("Parsing regions...")
    regions = parse_regions(region_file)
    print(f"Found {len(regions)} regions")
    
    print("Parsing province definitions...")
    province_names = parse_definition(definition_file)
    print(f"Found {len(province_names)} province names")
    
    # Build the final mapping: region -> provinces (with id and name)
    region_provinces = {}
    
    for region_name, area_list in regions.items():
        provinces = []
        for area_name in area_list:
            if area_name in areas:
                for province_id in areas[area_name]:
                    province_info = {
                        "id": province_id,
                        "name": province_names.get(province_id, f"Unknown Province {province_id}")
                    }
                    provinces.append(province_info)
        
        if provinces:
            region_provinces[region_name] = provinces
    
    # Write to JSON file
    output_file = 'region_provinces.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(region_provinces, f, indent=2, ensure_ascii=False)
    
    print(f"\nGenerated {output_file} with {len(region_provinces)} regions")
    
    # Print summary
    total_provinces = sum(len(p) for p in region_provinces.values())
    print(f"Total provinces across all regions: {total_provinces}")

if __name__ == '__main__':
    main()
