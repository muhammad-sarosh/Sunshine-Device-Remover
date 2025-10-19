# Sunshine Device Remover

A tool to delete or list moonlight device entries from the Sunshine state file (`sunshine_state.json`) on Linux or Windows. Deleted devices with require pin reauthentication. Available as both a user-friendly GUI application and a command-line tool.

![Sunshine Device Remover GUI](assets/screenshot.png)

## Features

- Delete a specific device by name
- Delete all devices except excluded ones (cmd-line version only)
- List all registered devices
- Automatically detects OS and uses the correct state file path
- Available as standalone executables (recommended) or Python scripts

## Download & Installation

### Option 1: Standalone Executables (Recommended)

**For most users, download the appropriate executable:**

- **Windows**: Download `sunshine-device-remover.exe` from the releases
- **Linux**: Download the AppImage file from the releases

No additional installation required! Just run the executable directly.

### Option 2: Command-Line Version (Python Required)

If you prefer the command-line interface or want to modify the code:

**Requirements:** Python 3.6+

**Setup:**

1. Clone or download this repository
2. Set the correct paths in the `remover.py` script:

Inside the script, edit this block to match your setup:

```python
config = SimpleNamespace(
    exclude = [],  # Add devices to keep when using --all
    state_file_windows = 'C:\\path\\to\\Sunshine\\config\\sunshine_state.json',
    state_file_linux = '/home/user/.config/sunshine/sunshine_state.json'
)
```

The `sunshine_state.json` file is typically located at:
- **Windows**: `Sunshine\config\sunshine_state.json` 
- **Linux**: `/home/user/.config/sunshine/sunshine_state.json`

## Usage

### GUI Application (Executables)

Simply run the downloaded executable file. The GUI provides an intuitive interface for:
- Viewing all registered devices
- Deleting specific devices  
- **Name Generator**: Creates unique device names to prevent duplicates

**Getting Started:**
1. Launch the executable
2. In the "Device Remover" section, click the **folder button** to browse and select your `sunshine_state.json` file
3. The file is typically located at: `Sunshine\config\sunshine_state.json`

#### Why Use the Name Generator?

When you add devices with the same name as previously deleted devices, Sunshine can cause the deleted entries to reappear in the `sunshine_state.json` file. This creates duplicates and makes the file unnecessarily large. 

The built-in name generator solves this by creating unique names that are never repeated, ensuring your device list stays clean and preventing duplicate entries.

### Command-Line Usage (Python Script)

**List all devices:**

```bash
python remover.py --list
```

**Delete a specific device:**

```bash
python remover.py --device "Laptop 2"
```

**Delete all devices (except excluded ones):**

Add the devices you want to **keep** in the `exclude` list inside the script, then run:

```bash
python remover.py --all
```

## Advanced: GUI Source Code

The `flet_python_files/` directory contains the source code for the GUI application. **These files are not meant for direct use** but are provided for developers who want to modify or understand the GUI implementation.

If you want to run the GUI from source:

1. Create a Python virtual environment:
   ```bash
   python -m venv gui_env
   ```

2. Activate the virtual environment:
   - **Windows**: `gui_env\Scripts\activate`
   - **Linux/Mac**: `source gui_env/bin/activate`

3. Install the required package:
   ```bash
   pip install flet
   ```

4. Run the GUI application:
   ```bash
   python flet_python_files/main.py
   ```

---

## Notes

* **For most users**: Use the standalone executables (GUI version) for the best experience
* The command-line version (`remover.py`) requires manual configuration of file paths
* This tool edits the `sunshine_state.json` file directly. Make a backup if needed
* Supports both Windows and Linux. Unsupported systems will be rejected
* You must restart Sunshine for the changes to take effect
* Only one of `--device`, `--all`, or `--list` can be used at a time (command-line version)
