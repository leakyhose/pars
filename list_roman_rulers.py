import json

def list_all_rulers(json_file):
    """Extract all unique rulers from roman_rulers.json"""
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Use a set of tuples to track unique rulers (name, dynasty, title)
    unique_rulers = set()
    
    for year, rulers in data.items():
        for ruler in rulers:
            ruler_tuple = (
                ruler.get('NAME', ''),
                ruler.get('DYNASTY', ''),
                ruler.get('TITLE', '')
            )
            unique_rulers.add(ruler_tuple)
    
    # Convert to sorted list
    rulers_list = sorted(unique_rulers, key=lambda x: (x[1], x[0]))  # Sort by dynasty, then name
    
    print(f"Total unique rulers: {len(rulers_list)}\n")
    print(f"{'NAME':<30} {'DYNASTY':<25} {'TITLE':<15}")
    print("-" * 70)
    
    for name, dynasty, title in rulers_list:
        print(f"{name:<30} {dynasty:<25} {title:<15}")
    
    return rulers_list

if __name__ == '__main__':
    rulers = list_all_rulers('rulers/roman_rulers.json')
