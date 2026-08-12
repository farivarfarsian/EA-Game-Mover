import ctypes
import sys
from pathlib import Path

def is_admin() -> bool:
    """Check if the current process is running as administrator."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False


def elevate() -> bool:
    """Re-launch the script as administrator via UAC.
    Returns True if a new admin process was successfully launched.
    Returns False if UAC was cancelled, pywin32 is missing, or another error occurred.
    In the False case the original process continues and shows the GUI.
    """
    if is_admin():
        return False

    try:
        # Prefer pywin32 (most reliable UAC prompt)
        import win32com.shell.shell as shell
        import win32com.shell.shellcon as shellcon

        params = ' '.join([f'"{arg}"' for arg in sys.argv[1:]]) if sys.argv[1:] else ''
        cmd = f'"{sys.argv[0]}" {params}'

        shell.ShellExecuteEx(
            nShow=shellcon.SW_SHOWNORMAL,
            fMask=shellcon.SEE_MASK_NOCLOSEPROCESS,
            lpVerb='runas',
            lpFile=sys.executable,
            lpParameters=cmd,
        )
        return True  # New elevated process started
    except ImportError:
        # Fallback: use ctypes + ShellExecute (no extra dependency)
        try:
            import ctypes
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, ' '.join(sys.argv), None, 1
            )
            return True
        except Exception as fallback_err:
            # Console will be hidden, so we show a messagebox later instead of printing
            return False
    except Exception as e:
        # UAC prompt was cancelled by the user (most common case) or another error occurred.
        # Since the console will be hidden, we show a messagebox instead of printing.
        import tkinter as tk
        from tkinter import messagebox
        # Create a hidden root so messagebox can be shown without a visible Tk window
        root = tk.Tk()
        root.withdraw()
        if "operation was canceled" in str(e).lower() or "cancelled" in str(e).lower() or "cancel" in str(e).lower():
            messagebox.showwarning(
                "Administrator Rights Required",
                "UAC elevation was cancelled by the user.\n\n"
                "The app requires administrator rights to delete the original game folder.\n"
                "Please run the program again and accept the UAC prompt."
            )
            root.destroy()
            sys.exit(1)
        else:
            messagebox.showerror("Elevation Error", f"Failed to elevate: {e}")
            root.destroy()
            return False

    # Fallback for pywin32 path (should not reach here often)
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk()
    root.withdraw()
    messagebox.showwarning(
        "Administrator Rights Required",
        "UAC elevation was cancelled or failed.\n\n"
        "The app requires administrator rights to delete the original game folder.\n"
        "Please run the program again and accept the UAC prompt."
    )
    root.destroy()
    sys.exit(1)


def ensure_admin() -> bool:
    """Ensure the script is running as admin.
    Returns True if we are now admin (or elevation succeeded).
    Returns False if elevation was cancelled or failed — in that case
    the original process continues and shows the GUI.
    """
    if is_admin():
        # No console output when running as admin (console will be hidden)
        return True

    # Try to elevate
    elevated = elevate()
    if elevated:
        sys.exit(0)  # Original non-admin process exits cleanly; new admin process will run

    # If we reach here, elevation failed gracefully and a messagebox was shown.
    # Continue with the GUI (user can still copy files, just can't delete the source).
    return False
