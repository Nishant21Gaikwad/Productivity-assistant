import os
import glob

agent_files = glob.glob('c:/Users/datta/Downloads/Assi Agent/agents/*.py')
for filepath in agent_files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    modified = content.replace('"gemini-2.5-flash"', '"gemini-2.0-flash-lite"')
    modified = modified.replace("'gemini-2.5-flash'", "'gemini-2.0-flash-lite'")

    if modified != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(modified)
        print(f"Fixed {os.path.basename(filepath)}")
print("Done")
