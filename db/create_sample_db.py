import sqlite3
import sqlite3
import os

# Folder containing all BNS section text files
SECTIONS_DIR = "sections"  # replace with your folder path

# Create SQLite database
conn = sqlite3.connect("sample.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS bns_act_sections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    section_no INTEGER NOT NULL,
    title TEXT,
    description TEXT NOT NULL
)
""")

# Read each txt file and insert into DB
for filename in os.listdir(SECTIONS_DIR):
    if filename.lower().endswith(".txt") and filename.startswith("bns_section_"):
        # Extract section number from file name
        section_no = int(filename.split("_")[-1].split(".")[0])
        
        file_path = os.path.join(SECTIONS_DIR, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read().strip()
        
        # Optional: first line as title, rest as description
        lines = text.split("\n")
        title = lines[0] if len(lines) > 1 else f"Section {section_no}"
        description = "\n".join(lines[1:]) if len(lines) > 1 else text
        
        # Insert into DB
        cursor.execute("""
        INSERT INTO bns_act_sections (section_no, title, description)
        VALUES (?, ?, ?)
        """, (section_no, title, description))

# Commit and close
conn.commit()
conn.close()

print(f"✅ sample.db created with {len(os.listdir(SECTIONS_DIR))} sections from {SECTIONS_DIR}/")
