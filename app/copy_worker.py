import os
import shutil
import threading
from pathlib import Path
from tkinter import messagebox

def copy_folder_with_progress(source: str, dest: str, progress_callback, stop_event=None):
    """Copy a folder (and all its contents/subfolders) into the given destination *parent*.
    Supports copying to drive root (e.g. F:\) by creating GameName folder there.
    """
    source_path = Path(source)
    dest_path = Path(dest)
    
    if not source_path.exists() or not source_path.is_dir():
        raise ValueError("Source does not exist")
    
    # Ensure destination parent exists. The game folder (with original name)
    # is created inside it by target_file.parent.mkdir() in the copy loop.
    # This works even if dest is a drive root like "F:\".
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # Precompute total size of **all** files recursively (this now correctly includes
    # every file inside the source folder and its subdirectories).
    total_size = 0
    for root_dir, _, files in os.walk(source_path):
        for file in files:
            file_path = Path(root_dir) / file
            total_size += file_path.stat().st_size
    
    if total_size == 0:
        progress_callback(100, "No files to copy")
        return True
    
    # Start copy
    bytes_copied = 0
    copied_files = 0
    
    def update_progress(current_file=""):
        """Call the callback with both progress % and current file path for UI display."""
        nonlocal bytes_copied, copied_files
        if total_size > 0:
            progress = int((bytes_copied / total_size) * 100)
        else:
            progress = 100
        progress_callback(progress, current_file)
    
    for root_dir, _, files in os.walk(source_path):
        for file in files:
            if stop_event and stop_event.is_set():
                return False
            
            file_path = Path(root_dir) / file
            rel_path = file_path.relative_to(source_path)
            # This ensures we copy the full folder: dest/<GameName>/...
            target_file = dest_path / source_path.name / rel_path
            
            # Create parent dirs if needed
            target_file.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                shutil.copy2(str(file_path), str(target_file))
                bytes_copied += file_path.stat().st_size
                copied_files += 1
                update_progress(str(file_path))
            except Exception as e:
                # Continue on error, but log
                print(f"Error copying {file_path}: {e}")
    
    update_progress("Copy finished")
    return True

def run_copy_gui(source: str, dest: str, copy_var: bool, app, stop_event=None, update_registry_callback=None):
    """Wrapper for GUI integration. stop_event allows cancellation.
    update_registry_callback is called after successful copy with (source_path, final_dest_path).
    """
    if stop_event is None:
        stop_event = threading.Event()
    
    def progress_callback(progress, current_file=""):
        """Update both the progress bar and the current file label."""
        if hasattr(app, 'progress_var'):
            app.progress_var.set(progress)
        if hasattr(app, 'current_file_var') and current_file:
            # Shorten long paths so they fit nicely in the UI
            display = str(current_file)
            if len(display) > 65:
                display = "..." + display[-62:]
            app.current_file_var.set(f"Copying: {display}")
        # Ensure UI updates from background thread are safe
        try:
            app.root.update_idletasks()
        except:
            pass
    
    try:
        success = copy_folder_with_progress(source, dest, progress_callback, stop_event)
        
        final_dest = None
        if success:
            # Build the final destination path (used for both registry and status)
            source_name = Path(source).name
            final_dest_path = Path(dest) / source_name
            final_dest = str(final_dest_path)
            if not final_dest.endswith("\\"):
                final_dest += "\\"
            
            # Safety check: verify destination was created.
            # Empty source folders are now allowed (per user request).
            if not final_dest_path.exists():
                app.status_label.config(text="Copy failed - destination folder is missing!")
                success = False
                final_dest = None
            else:
                app.current_file_var.set("Copy finished successfully")
                app.status_label.config(text="Copy complete!")
            
            if success:
                if copy_var:
                    result = messagebox.askyesno("Delete Source?", 
                        "Copy finished. Do you want to delete the original game folder?")
                    if result:
                        try:
                            shutil.rmtree(source)
                            app.status_label.config(text="Source deleted.")
                            app.current_file_var.set("Source folder deleted")
                        except Exception as e:
                            app.status_label.config(text=f"Error deleting source: {e}")
                            app.current_file_var.set(f"Delete failed: {e}")
                    else:
                        app.status_label.config(text="Source kept intact.")
                        app.current_file_var.set("Source folder kept")
                else:
                    app.status_label.config(text="Copy completed (registry updated).")
                    app.current_file_var.set("Copy operation completed")
        else:
            app.current_file_var.set("Operation cancelled by user")
            app.status_label.config(text="Copy cancelled.")
        
        # Registry update (main requested feature) — only if copy truly succeeded
        if update_registry_callback and final_dest and success:
            app.status_label.config(text="Updating EA Games registry...")
            try:
                update_registry_callback(source, final_dest)
            except Exception as reg_err:
                app.status_label.config(text=f"Registry update error: {reg_err}")
        
    except Exception as e:
        app.current_file_var.set(f"Error: {e}")
        app.status_label.config(text=f"Error: {e}")
    finally:
        # Reset UI state on the app instance
        app.copying = False
        app.start_btn.config(state="normal")
        app.cancel_btn.config(state="disabled")
        # Keep the final status visible for a moment before resetting the file label
        app.root.after(1500, lambda: app.current_file_var.set("Ready to copy...") if not app.copying else None)

def start_copy_thread(source: str, dest: str, copy_var: bool, app, stop_event=None, update_registry_callback=None):
    """Start the copy in a thread.
    update_registry_callback is passed through to run_copy_gui for post-copy EA registry update.
    """
    thread = threading.Thread(
        target=run_copy_gui,
        args=(source, dest, copy_var, app, stop_event),
        kwargs={"update_registry_callback": update_registry_callback},
        daemon=True
    )
    thread.start()
