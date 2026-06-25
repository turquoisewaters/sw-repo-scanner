import os
import sys
import argparse

# Default exclusions for Repository Mode
IGNORE_DIRS = {'.git', '.github', '__pycache__', 'node_modules', 'venv', '.venv', 'env', '.idea', '.vscode'}
IGNORE_EXTS = {'.pyc', '.pyo', '.pyd', '.db', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.pdf', '.zip', '.tar', '.gz'}
OUTPUT_FILE_NAME = "consolidated_repo.txt"

def generate_tree(dir_path, prefix="", ignore_dirs=IGNORE_DIRS, ignore_exts=IGNORE_EXTS):
    """Recursively generates a visual text tree of a directory."""
    try:
        entries = sorted(
            [e for e in os.scandir(dir_path) if e.name not in ignore_dirs],
            key=lambda e: e.name
        )
    except PermissionError:
        return ""
    
    tree_str = ""
    for i, entry in enumerate(entries):
        connector = "└── " if i == len(entries) - 1 else "├── "
        if entry.is_dir():
            tree_str += f"{prefix}{connector}{entry.name}/\n"
            next_prefix = prefix + ("    " if i == len(entries) - 1 else "│   ")
            tree_str += generate_tree(entry.path, next_prefix, ignore_dirs, ignore_exts)
        else:
            _, ext = os.path.splitext(entry.name)
            if ext not in ignore_exts and entry.name != OUTPUT_FILE_NAME:
                tree_str += f"{prefix}{connector}{entry.name}\n"
    return tree_str

def write_file_content(outfile, filepath, rel_path):
    """Writes wrapped file contents to the output file safely."""
    outfile.write(f'<file path="{rel_path}">\n')
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as infile:
            outfile.write(infile.read())
    except Exception as e:
        outfile.write(f"[Error reading file: {str(e)}]\n")
    outfile.write(f"\n</file>\n\n")

def scan_repository(repo_path, output_file):
    """MODE 1: Scans the entire repository recursively (minus ignored items)."""
    print(f"📁 Running in Repository Mode: Scanning all of '{repo_path}'...")
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # 1. Structure
        outfile.write("========================================================================\n")
        outfile.write(f"REPOSITORY STRUCTURE: {repo_path}\n")
        outfile.write("========================================================================\n\n")
        outfile.write(generate_tree(repo_path))
        outfile.write("\n========================================================================\n")
        outfile.write("FILE CONTENTS\n")
        outfile.write("========================================================================\n\n")

        # 2. Content
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            for file in sorted(files):
                if file == OUTPUT_FILE_NAME:
                    continue
                _, ext = os.path.splitext(file)
                if ext in IGNORE_EXTS:
                    continue
                
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, repo_path)
                write_file_content(outfile, full_path, rel_path)

def scan_selective(items, output_file):
    """MODE 2: Scans only user-specified files and directories."""
    print(f"🎯 Running in Selective Mode: Scanning {len(items)} specified targets...")
    with open(output_file, 'w', encoding='utf-8') as outfile:
        outfile.write("========================================================================\n")
        outfile.write("SELECTIVE TARGET LIST\n")
        outfile.write("========================================================================\n")
        for item in items:
            status = "[Folder]" if os.path.isdir(item) else "[File]"
            outfile.write(f"├── {status} {item}\n")
        outfile.write("\n========================================================================\n")
        outfile.write("FILE CONTENTS\n")
        outfile.write("========================================================================\n\n")

        for item in items:
            if not os.path.exists(item):
                outfile.write(f"<!-- ERROR: Path '{item}' does not exist -->\n\n")
                continue

            if os.path.isfile(item):
                if os.path.basename(item) == OUTPUT_FILE_NAME:
                    continue
                write_file_content(outfile, item, item)
            
            elif os.path.isdir(item):
                # For directories in selective mode, recursively grab files within them
                for root, _, files in os.walk(item):
                    for file in sorted(files):
                        if file == OUTPUT_FILE_NAME:
                            continue
                        _, ext = os.path.splitext(file)
                        if ext in IGNORE_EXTS:
                            continue
                        full_path = os.path.join(root, file)
                        write_file_content(outfile, full_path, full_path)

def main():
    parser = argparse.ArgumentParser(description="Consolidate repository files for Gemini processing.")
    parser.add_argument(
        '-s', '--selective', 
        nargs='+', 
        metavar='PATH',
        help='Scan only these specific files and/or directories.'
    )
    parser.add_argument(
        'repo_dir', 
        nargs='?', 
        default='.', 
        help='Directory to scan recursively in default mode (default: current directory).'
    )
    
    args = parser.parse_args()

    if args.selective:
        scan_selective(args.selective, OUTPUT_FILE_NAME)
    else:
        scan_repository(args.repo_dir, OUTPUT_FILE_NAME)
        
    print(f"✅ Finished! Output written to: {OUTPUT_FILE_NAME}")

if __name__ == "__main__":
    main()
