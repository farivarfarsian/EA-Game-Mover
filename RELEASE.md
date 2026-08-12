# EA Game Mover v1.0.0

**Initial Release**

A clean Windows utility to move EA App games to a new location while automatically updating the Windows Registry.

### Features
- Full game folder copy (preserves original folder name)
- Automatic update of `Install Dir` in `HKEY_LOCAL_MACHINE\SOFTWARE\EA Games`
- Live progress with current file display
- Safe cancellation
- Detects and can close EA Desktop / EABackgroundService
- Optional source deletion after copy
- Centered GUI with no console window
- Requires Administrator rights for registry and process control

### Download
- `EA-Game-Mover.exe` (standalone, no Python required)

**SHA-256:** (Run `Get-FileHash EA-Game-Mover.exe -Algorithm SHA256` in PowerShell to verify)

### Usage
1. Run as Administrator
2. If prompted, allow the tool to close EA processes
3. Select source game folder and destination parent folder
4. Click **Start**

**Note:** Always run with administrator privileges for full functionality.

---

Built with Python + Tkinter + PyInstaller  
Released on 2026-08-13