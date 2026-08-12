# EA App Game Mover

A professional Windows utility that safely moves EA App / Origin games to a new location while automatically updating the Windows Registry.

Created with care for the PC gaming community. Enjoy your newly organized game library!

---

## Features

- **Full folder copy** — Copies the entire game folder (including all subfolders and files) to a new parent location.
- **Automatic Registry Update** — Finds the corresponding key under `HKEY_LOCAL_MACHINE\SOFTWARE\EA Games` and updates the `Install Dir` value to point to the new location (the primary purpose of this tool).
- **Optional Source Deletion** — After a successful copy, optionally delete the original folder to free up space.
- **Live Progress** — Real-time progress bar + current file being copied.
- **Safe Cancellation** — Cancel button that stops the copy at the next file boundary.
- **EA Process Management** — Automatically detects `EADesktop.exe` and `EABackgroundService.exe`. Prompts the user to close them before proceeding.
- **Administrator Handling** — Requests elevation via UAC. If declined, continues with limited functionality (copy works, registry update and source deletion may not).
- **Clean GUI** — Modern Tkinter interface, centered on screen, no console window when run as `.pyw` or packaged.
- **Robust Error Handling** — Graceful handling of empty folders, permission issues, missing registry keys, and copy failures.

---

## Requirements

- **Windows 10 or 11** (64-bit)
- **Python 3.8+** (tested with 3.12+)
- Administrator rights (strongly recommended for registry writes and process termination)
- `psutil` package (automatically installed by the setup)

---

## Installation & Usage

### Option 1: Run from source (recommended for development)

1. Clone or download this repository.
2. (Optional but recommended) Rename `main.py` to `main.pyw` to hide the console window:
   ```powershell
   ren main.py main.pyw
   ```
3. Install dependencies:
   ```powershell
   pip install psutil
   ```
4. Run the application:
   ```powershell
   python main.pyw
   ```

### Option 2: Build a standalone executable (no Python required)

```powershell
pip install pyinstaller
pyinstaller --noconsole --onefile --name "EA Game Mover" main.py
```

The executable will be in the `dist\` folder.

---

## How to Use

1. **Launch the app** (run as Administrator for full functionality).
2. If EA Desktop or Background Service is running, you will be prompted to let the tool close them.
3. Select the **Current Game Folder** (the full game folder you want to move, e.g. `D:\Games\Battlefield 1`).
4. Select the **Destination Parent Folder** (the location where the game folder should be placed, e.g. `E:\Games`).  
   - The tool will create a subfolder with the original name inside it.
5. (Optional) Uncheck "Copy the game" if you only want to update the registry.
6. Click **Start**.
7. Monitor progress in the live file list and progress bar.
8. After completion, the registry is automatically updated and you are offered the option to delete the original folder.

---

## Important Notes

- **Registry Path**: `HKEY_LOCAL_MACHINE\SOFTWARE\EA Games\[GameName]`
- **Value Updated**: `Install Dir` (REG_SZ) — set to the new full path with trailing backslash.
- **Process Names**: `EADesktop.exe`, `EABackgroundService.exe`
- The tool **will not create** registry keys — it only updates existing ones.
- Always run as Administrator for best results (registry + process kill).
- The copy is atomic per file — you can safely cancel at any time.

---

## Project Structure

```
EA App Game Mover/
├── main.py                 # Entry point (rename to .pyw to hide console)
|
├── README.md
├── app/
│   ├── __init__.py
│   ├── admin.py            # UAC elevation logic
│   ├── gui.py              # Main Tkinter interface + logic
│   ├── copy_worker.py      # Background copy thread with progress
│   ├── registry.py         # Read/write EA Games registry keys
│   └── process.py          # Detect and terminate EA processes
└── (build artifacts)
```

---

## Development

- **Python packages used**: `tkinter` (built-in), `psutil`, `pywin32` (optional for better UAC).
- All UI updates are thread-safe.
- Registry operations are read-only for discovery and write-only for updates.

---

## License

This project is provided as-is for personal use. EA, Origin, and related trademarks belong to Electronic Arts Inc.

---