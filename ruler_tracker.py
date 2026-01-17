import os
import re
import json
import argparse
from pathlib import Path

def parse_country_file(filepath):
    """Parse a country file and extract ruler history."""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Extract tag and name from filename (e.g., "ALB - Albania.txt")
    filename = os.path.basename(filepath)
    match = re.match(r'(\w+)\s*-\s*(.+)\.txt', filename)
    if not match:
        return None
    
    tag = match.group(1).strip()
    country_name = match.group(2).strip()
    
    # Parse initial monarch (at game start, if any)
    initial_monarch = None
    
    # Look for monarch block at the start (not inside a date block)
    # This is tricky - we need to find monarch blocks that aren't inside date entries
    
    # Parse date entries for monarch changes
    # Format: YEAR.MONTH.DAY = { ... }
    history = []
    
    # Find all date entries and extract their content (handling nested braces)
    date_start_pattern = r'(\d+)\.(\d+)\.(\d+)\s*=\s*\{'
    
    for match in re.finditer(date_start_pattern, content):
        year = int(match.group(1))
        month = int(match.group(2))
        day = int(match.group(3))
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
        
        # Check for monarch block
        monarch_match = re.search(r'monarch\s*=\s*\{', block_content)
        if monarch_match:
            monarch_start = monarch_match.end()
            
            # Find the closing brace for monarch block
            brace_count = 1
            monarch_pos = monarch_start
            while monarch_pos < len(block_content) and brace_count > 0:
                if block_content[monarch_pos] == '{':
                    brace_count += 1
                elif block_content[monarch_pos] == '}':
                    brace_count -= 1
                monarch_pos += 1
            
            monarch_block = block_content[monarch_start:monarch_pos-1]
            
            # Extract monarch name
            name_match = re.search(r'name\s*=\s*"([^"]+)"', monarch_block)
            if name_match:
                monarch_name = name_match.group(1)
                
                # Extract dynasty if present
                dynasty_match = re.search(r'dynasty\s*=\s*"([^"]+)"', monarch_block)
                dynasty = dynasty_match.group(1) if dynasty_match else None
                
                entry = {
                    'year': year,
                    'month': month,
                    'day': day,
                    'name': monarch_name
                }
                if dynasty:
                    entry['dynasty'] = dynasty
                
                history.append(entry)
    
    # Sort history by date
    history.sort(key=lambda x: (x['year'], x['month'], x['day']))
    
    return {
        'tag': tag,
        'country_name': country_name,
        'history': history
    }


def get_ruler_at_year(country_data, year):
    """Get the ruler of a country at the end of a specific year."""
    ruler_name = None
    dynasty = None
    
    for entry in country_data['history']:
        if entry['year'] > year:
            break
        ruler_name = entry['name']
        dynasty = entry.get('dynasty')
    
    return ruler_name, dynasty


def track_tag_rulers(countries_dir, tag, start_year=2, end_year=2000, title=None):
    """Track rulers of a tag for each year."""
    
    # Find the country file for this tag
    countries_path = Path(countries_dir)
    
    if not countries_path.exists():
        print(f"ERROR: Countries directory does not exist: {countries_dir}")
        return None
    
    country_data = None
    available_tags = []
    
    for filepath in countries_path.glob('*.txt'):
        filename = os.path.basename(filepath)
        # Extract tag from filename (e.g., "ALB - Albania.txt" -> "ALB")
        match = re.match(r'(\w+)\s*-', filename)
        if match:
            file_tag = match.group(1)
            available_tags.append(file_tag)
            if file_tag.upper() == tag.upper():
                country_data = parse_country_file(filepath)
                break
    
    if not country_data:
        print(f"Could not find country file for tag: {tag}")
        print(f"Available tags in {countries_dir}:")
        # Show first 20 tags as examples
        available_tags.sort()
        print(f"  {', '.join(available_tags[:20])}...")
        print(f"  (Total: {len(available_tags)} tags)")
        return None
    
    print(f"Parsed country file for: {country_data['country_name']} ({country_data['tag']})")
    print(f"Found {len(country_data['history'])} ruler entries")
    
    # Build yearly snapshots
    yearly_data = {}
    
    for year in range(start_year, end_year + 1):
        ruler_name, dynasty = get_ruler_at_year(country_data, year)
        
        if ruler_name:
            ruler_entry = {"name": ruler_name}
            if dynasty:
                ruler_entry["dynasty"] = dynasty
            if title:
                ruler_entry["title"] = title
            yearly_data[str(year)] = ruler_entry
        else:
            yearly_data[str(year)] = None
    
    # Build result with metadata
    result = {
        "tag": country_data['tag'],
        "country": country_data['country_name']
    }
    if title:
        result["title"] = title
    result["rulers"] = yearly_data
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Track rulers of a country tag over time')
    parser.add_argument('tag', help='The tag to track (e.g., ROM, PAP, BYZ, ALB)')
    parser.add_argument('--start', '-s', type=int, default=2,
                        help='Start year (default: 2)')
    parser.add_argument('--end', '-e', type=int, default=2000,
                        help='End year (default: 2000)')
    parser.add_argument('--output', '-o', default=None,
                        help='Output file path (default: <TAG>_rulers.json)')
    parser.add_argument('--title', '-t', default=None,
                        help='Title to assign to all rulers (e.g., "Emperor", "King", "Sultan")')
    
    args = parser.parse_args()
    
    # Always use the countries folder in the current directory
    countries_dir = 'countries'
    
    tag = args.tag.upper()
    output_file = args.output if args.output else f"{tag}_rulers.json"
    
    print(f"Tracking rulers for tag: {tag}")
    print(f"Year range: {args.start} - {args.end}")
    if args.title:
        print(f"Ruler title: {args.title}")
    
    result = track_tag_rulers(countries_dir, tag, args.start, args.end, args.title)
    
    if result:
        # Write to JSON file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"Output written to: {output_file}")
        
        # Print summary
        rulers_data = result.get('rulers', {})
        non_empty_years = sum(1 for r in rulers_data.values() if r is not None)
        print(f"Years with a ruler: {non_empty_years}")
        
        # List unique rulers
        unique_rulers = set()
        for r in rulers_data.values():
            if r:
                unique_rulers.add(r['name'])
        print(f"Unique rulers: {len(unique_rulers)}")


if __name__ == '__main__':
    main()
