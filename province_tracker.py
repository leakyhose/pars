import os
import re
import json
import argparse
from pathlib import Path

def parse_province_file(filepath):
    """Parse a province file and extract ownership/control history."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Extract province ID and name from filename (e.g., "118 - Roma.txt")
    filename = os.path.basename(filepath)
    match = re.match(r'(\d+)\s*-\s*(.+)\.txt', filename)
    if not match:
        return None
    
    province_id = int(match.group(1))
    province_name = match.group(2).strip()
    
    # Parse initial owner and controller (state at year 2 AD)
    initial_owner = None
    initial_controller = None
    
    # Look for initial owner = TAG and controller = TAG at the start
    owner_match = re.search(r'^owner\s*=\s*(\w+)', content, re.MULTILINE)
    controller_match = re.search(r'^controller\s*=\s*(\w+)', content, re.MULTILINE)
    
    if owner_match:
        initial_owner = owner_match.group(1)
    if controller_match:
        initial_controller = controller_match.group(1)
    
    # Parse date entries for ownership/control changes
    # Format: YEAR.MONTH.DAY = { ... }
    history = []
    
    # Find all date entries and extract their content (handling nested braces)
    date_start_pattern = r'(\d+)\.(\d+)\.(\d+)\s*=\s*\{'
    
    for match in re.finditer(date_start_pattern, content):
        year = int(match.group(1))
        start_pos = match.end()
        
        # Find matching closing brace (handling nested braces)
        brace_count = 1
        pos = start_pos
        while pos < len(content) and brace_count > 0:
            if content[pos] == '{':
                brace_count += 1
            elif content[pos] == '}':
                brace_count -= 1
            pos += 1
        
        block_content = content[start_pos:pos-1]
        
        entry = {'year': year}
        
        # Check for owner change (not inside nested blocks)
        owner_change = re.search(r'(?<!\{)\bowner\s*=\s*(\w+)', block_content)
        if owner_change:
            entry['owner'] = owner_change.group(1)
        
        # Check for controller change - look for controller = TAG pattern
        # Handle the case where controller might be inside or outside revolt block
        controller_change = re.search(r'\bcontroller\s*=\s*(\w+)', block_content)
        if controller_change:
            entry['controller'] = controller_change.group(1)
        
        # Check for revolt with content (rebels controlling) - if we see revolt = { type = ...
        revolt_with_content = re.search(r'revolt\s*=\s*\{\s*type\s*=', block_content)
        if revolt_with_content:
            # If there's a revolt with content, check if controller is explicitly set
            # If not, default to REB
            if 'controller' not in entry:
                entry['controller'] = 'REB'
        
        # Check for revolt = {} which means revolt ended
        revolt_end = re.search(r'revolt\s*=\s*\{\s*\}', block_content)
        if revolt_end:
            entry['revolt_ended'] = True
        
        if 'owner' in entry or 'controller' in entry or 'revolt_ended' in entry:
            history.append(entry)
    
    # Sort history by year
    history.sort(key=lambda x: x['year'])
    
    return {
        'id': province_id,
        'name': province_name,
        'initial_owner': initial_owner,
        'initial_controller': initial_controller,
        'history': history
    }


def get_province_state_at_year(province_data, year):
    """Get the owner and controller of a province at a specific year."""
    owner = province_data['initial_owner']
    controller = province_data['initial_controller']
    
    for entry in province_data['history']:
        if entry['year'] > year:
            break
        if 'owner' in entry:
            owner = entry['owner']
        if 'controller' in entry:
            controller = entry['controller']
        if entry.get('revolt_ended'):
            # When revolt ends, controller reverts to owner
            controller = owner
    
    return owner, controller


def track_tag_provinces(provinces_dir, tag, start_year=2, end_year=2000):
    """Track all provinces owned or controlled by a tag for each year."""
    
    # Parse all province files
    provinces = []
    provinces_path = Path(provinces_dir)
    
    for filepath in provinces_path.glob('*.txt'):
        province_data = parse_province_file(filepath)
        if province_data:
            provinces.append(province_data)
    
    print(f"Parsed {len(provinces)} province files")
    
    # Build yearly snapshots
    yearly_data = {}
    all_tags = set()  # Track all tags encountered
    
    for year in range(start_year, end_year + 1):
        year_provinces = []
        
        for province in provinces:
            owner, controller = get_province_state_at_year(province, year)
            
            # Include if tag owns OR controls the province
            if owner == tag or controller == tag:
                # Determine what to show in CONTROL field
                if owner == tag:
                    # Tag owns it - show controller if different
                    if controller and controller != tag:
                        control_display = controller
                        all_tags.add(controller)  # Track this tag
                    else:
                        control_display = ""
                else:
                    # Tag controls it but doesn't own - show owner as context? 
                    # Actually per user request, just show controller status
                    # Since we're tracking from tag's perspective and tag controls it
                    control_display = ""  # Tag is the controller
                    all_tags.add(owner)  # Track the owner tag
                
                year_provinces.append({
                    "ID": province['id'],
                    "NAME": province['name'],
                    "CONTROL": control_display
                })
        
        # Sort by province ID
        year_provinces.sort(key=lambda x: x['ID'])
        yearly_data[str(year)] = year_provinces
    
    # Add tags list at the beginning
    result = {"tags": sorted(list(all_tags))}
    result.update(yearly_data)
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Track province ownership by tag over time')
    parser.add_argument('tag', help='The tag to track (e.g., ROM, PAP, BYZ)')
    parser.add_argument('--provinces', '-p', default='provinces', 
                        help='Path to provinces directory (default: provinces)')
    parser.add_argument('--start', '-s', type=int, default=2,
                        help='Start year (default: 2)')
    parser.add_argument('--end', '-e', type=int, default=2000,
                        help='End year (default: 2000)')
    parser.add_argument('--output', '-o', default=None,
                        help='Output file path (default: <TAG>.json)')
    
    args = parser.parse_args()
    
    tag = args.tag.upper()
    output_file = args.output if args.output else f"{tag}.json"
    
    print(f"Tracking provinces for tag: {tag}")
    print(f"Year range: {args.start} - {args.end}")
    print(f"Provinces directory: {args.provinces}")
    
    yearly_data = track_tag_provinces(args.provinces, tag, args.start, args.end)
    
    # Write to JSON file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(yearly_data, f, indent=2, ensure_ascii=False)
    
    print(f"Output written to: {output_file}")
    
    # Print summary
    total_entries = sum(len(provinces) for provinces in yearly_data.values())
    non_empty_years = sum(1 for provinces in yearly_data.values() if provinces)
    print(f"Total province-year entries: {total_entries}")
    print(f"Years with at least one province: {non_empty_years}")


if __name__ == '__main__':
    main()
