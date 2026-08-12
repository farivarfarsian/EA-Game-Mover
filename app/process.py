import psutil
from tkinter import messagebox
import time

def is_ea_process_running() -> bool:
    """Check if any EA-related process is running.
    Returns True if EA Desktop or EABackgroundService is found.
    """
    ea_processes = {"eadesktop.exe", "eabackgroundservice.exe"}
    for proc in psutil.process_iter(['name']):
        try:
            name = proc.info['name']
            if name and name.lower() in ea_processes:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False


def get_running_ea_processes() -> list:
    """Return list of running EA process objects for termination."""
    ea_processes = {"eadesktop.exe", "eabackgroundservice.exe"}
    running = []
    for proc in psutil.process_iter(['name', 'pid']):
        try:
            if proc.info['name'] and proc.info['name'].lower() in ea_processes:
                running.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return running


def kill_ea_processes() -> str:
    """Attempt to terminate EA Desktop and EABackgroundService.
    Returns a status message with results.
    """
    processes = get_running_ea_processes()
    if not processes:
        return "No EA processes were running."

    killed = []
    failed = []
    
    for proc in processes:
        try:
            name = proc.info['name']
            proc.terminate()  # graceful terminate first
            time.sleep(0.5)
            if proc.is_running():
                proc.kill()   # force kill if still alive
            killed.append(name)
        except Exception as e:
            failed.append(f"{proc.info.get('name', 'Unknown')} ({e})")
    
    if killed and not failed:
        return f"Successfully closed: {', '.join(killed)}"
    elif killed:
        return f"Closed: {', '.join(killed)}. Failed: {', '.join(failed)}"
    else:
        return f"Failed to close EA processes: {', '.join(failed)}"
