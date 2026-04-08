import os
import glob

agent_files = glob.glob('c:/Users/datta/Downloads/Assi Agent/agents/*.py')
for filepath in agent_files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    modified = content.replace('"gemini-1.5-flash"', '"gemini-2.5-flash"')
    modified = modified.replace("'gemini-1.5-flash'", "'gemini-2.5-flash'")
    
    # Just in case 2.0 was lingering
    modified = modified.replace('"gemini-2.0-flash"', '"gemini-2.5-flash"')
    modified = modified.replace("'gemini-2.0-flash'", "'gemini-2.5-flash'")

    if modified != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(modified)
        print(f"Fixed {os.path.basename(filepath)}")
print("Done")
