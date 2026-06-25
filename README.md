# Repository Consolidator for LLMs

A lightweight Python utility designed to package your source code repositories into a single, structured text file. This makes it incredibly easy to feed entire codebases or specific files into Large Language Models (LLMs) like Gemini, Claude, or ChatGPT for context-aware code reviews, debugging, or feature generation.

## Features

* Two Operational Modes: Scan an entire repository automatically, or target selective files and folders.
* Visual Directory Tree: Generates an ASCII tree structure of your project layout at the top of the output file (in full repository mode).
* LLM-Friendly Tagging: Wraps each file's contents inside XML-style `<file path="...">` tags for seamless parsing by LLMs.
* Smart Exclusions: Automatically skips version control noise, dependency folders (`node_modules`, `venv`), binary assets, and media files.
* Encoding Resilient: Uses UTF-8 reading with graceful error replacement to handle mixed or corrupted file types without crashing.

## Installation

No external dependencies are required. Just download or copy the script into your project environment, ensuring you have Python 3.6+ installed.

```bash
# Clone or place the script in your environment
chmod +x consolidate.py  # Optional: Make executable on Unix systems
```

## Usage

The script outputs all results to a single file named `consolidated_repo.txt` in the execution directory.

### 1. Repository Mode (Default)
Scans the current directory (or a specified target directory) recursively. It respects default blocklists for directories and file extensions.

```bash
# Scan the current directory
python consolidate.py

# Scan a specific directory path
python consolidate.py /path/to/your/project
```

### 2. Selective Mode
Scans only the specific files or folders you explicitly pass to the script. This is perfect for when you only want to feed specific modules or context to an LLM.

```bash
# Scan specific files and folders
python consolidate.py --selective src/core/ utils/helpers.py main.py
```

Short flag equivalent:
```bash
python consolidate.py -s src/core/ utils/helpers.py main.py
```

## Default Filtering Behaviour

To keep the token count efficient and avoid polluting the LLM context, the script automatically ignores the following:

Category	Ignored Items
**Directories**	`.git`, `.github`, `pycache`, `node_modules`, `venv`, `.venv`, `env`, `.idea`, `.vscode`
**Extensions**	`.pyc`, `.pyo`, `.pyd`, `.db`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.ico`, `.pdf`, `.zip`, `.tar`, `.gz`
**Output Protection**	The script always skips its own output file (`consolidated_repo.txt`) to prevent infinite recursion.

## Output File Structure Example

When running in Repository Mode, the generated `consolidated_repo.txt` file looks like this:

```text
REPOSITORY STRUCTURE: .
├── main.py
├── src/
│   ├── core.py
│   └── utils.py
└── README.md

======================================================================== FILE CONTENTS
<file path="main.py">
import sys
# Code content here...
</file>

<file path="src/core.py">
# Code content here...
</file>
```