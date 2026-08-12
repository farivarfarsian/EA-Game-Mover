import winreg
from pathlib import Path
from typing import Optional

def find_game_key(game_folder_name: str) -> Optional[str]:
    """Find the exact registry subkey under EA Games that matches the game folder name.
    Returns the full registry path (e.g. SOFTWARE\\EA Games\\Battlefield 1) or None.
    Only reads — never creates keys.
    """
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\EA Games", 0, winreg.KEY_READ) as ea_key:
            index = 0
            while True:
                try:
                    subkey_name = winreg.EnumKey(ea_key, index)
                    index += 1
                    
                    # Primary match: registry key name often equals the game folder name
                    if subkey_name.lower() == game_folder_name.lower():
                        return f"SOFTWARE\\EA Games\\{subkey_name}"
                    
                    # Fallback: check DisplayName value
                    try:
                        with winreg.OpenKey(ea_key, subkey_name, 0, winreg.KEY_READ) as game_key:
                            display_name, _ = winreg.QueryValueEx(game_key, "DisplayName")
                            if str(display_name).lower() == game_folder_name.lower():
                                return f"SOFTWARE\\EA Games\\{subkey_name}"
                    except FileNotFoundError:
                        pass  # No DisplayName
                except OSError:
                    break  # No more keys
    except FileNotFoundError:
        return None  # EA Games key doesn't exist
    except Exception:
        pass
    return None


def update_install_dir(reg_path: str, new_install_dir: str) -> bool:
    """Update the 'Install Dir' REG_SZ value.
    new_install_dir should end with a backslash (standard EA format).
    Requires administrator rights. Returns True on success.
    """
    if not new_install_dir.endswith("\\"):
        new_install_dir += "\\"
    
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "Install Dir", 0, winreg.REG_SZ, new_install_dir)
        return True
    except FileNotFoundError:
        return False  # Key or value doesn't exist
    except PermissionError:
        return False  # Not running as admin
    except Exception:
        return False


def get_current_install_dir(reg_path: str) -> Optional[str]:
    """Return current 'Install Dir' value (for debugging)."""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, "Install Dir")
            return str(value)
    except Exception:
        return None
