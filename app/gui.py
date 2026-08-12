import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pathlib import Path
from app.copy_worker import start_copy_thread
from app.registry import find_game_key, update_install_dir
from app.process import is_ea_process_running, kill_ea_processes

class GameMoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EA App Game Mover")
        self.root.geometry("500x420")
        self.root.resizable(False, False)
        
        # Center the window on the primary screen
        self.center_window()
        
        self.current_source = tk.StringVar()
        self.current_dest = tk.StringVar()
        self.copying = False
        self.progress_var = tk.DoubleVar(value=0)
        self.current_file_var = tk.StringVar(value="Ready to copy...")
        self.stop_event = None
        
        # Check for running EA processes before showing GUI
        self._check_ea_processes()
        
        self.create_widgets()
    
    def center_window(self):
        """Center the main window on the screen."""
        self.root.update_idletasks()  # Let Tk calculate proper size first
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="EA App Game Mover", font=("Segoe UI", 16, "bold"))
        title.pack(pady=(20, 10))
        
        # Source frame
        source_frame = ttk.LabelFrame(self.root, text="Current Game Folder (will be copied entirely)")
        source_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Entry(source_frame, textvariable=self.current_source, width=60).pack(side="left", padx=10, pady=10)
        ttk.Button(source_frame, text="Browse...", command=self.browse_source).pack(side="left", padx=10)
        
        # Dest frame
        dest_frame = ttk.LabelFrame(self.root, text="Destination Parent Folder (subfolder will be created inside)")
        dest_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Entry(dest_frame, textvariable=self.current_dest, width=60).pack(side="left", padx=10, pady=10)
        ttk.Button(dest_frame, text="Browse...", command=self.browse_dest).pack(side="left", padx=10)
        
        # Copy checkbox
        self.copy_var = tk.BooleanVar(value=True)
        copy_check = ttk.Checkbutton(self.root, text="Copy the game", variable=self.copy_var, command=self.toggle_start_state)
        copy_check.pack(anchor="w", padx=20, pady=5)
        
        # Progress
        progress_frame = ttk.LabelFrame(self.root, text="Copy Progress")
        progress_frame.pack(fill="x", padx=20, pady=5)
        
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100, mode="determinate")
        self.progress_bar.pack(fill="x", padx=10, pady=10)
        
        self.current_file_label = ttk.Label(
            progress_frame,
            textvariable=self.current_file_var,
            font=("Segoe UI", 9),
            foreground="gray"
        )
        self.current_file_label.pack(fill="x", padx=10, pady=(0, 5))
        
        self.status_label = ttk.Label(self.root, text="Ready", font=("Segoe UI", 10))
        self.status_label.pack(pady=5)

        # UI labels were updated above to clarify the new "copy whole folder" behavior
        
        # Buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=15)
        
        self.start_btn = ttk.Button(button_frame, text="Start", command=self.start_operation)
        self.start_btn.pack(side="left", padx=10)
        
        self.cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.cancel_operation, state="disabled")
        self.cancel_btn.pack(side="left", padx=10)
        
        self.quit_btn = ttk.Button(button_frame, text="Quit", command=self.quit_app)
        self.quit_btn.pack(side="left", padx=10)
        
        # Disable start initially
        self.toggle_start_state()
    
    def toggle_start_state(self):
        if self.copy_var.get():
            self.start_btn.config(state="normal")
        else:
            self.start_btn.config(state="disabled")
    
    def browse_source(self):
        folder = filedialog.askdirectory(title="Select Current Game Folder")
        if folder:
            self.current_source.set(folder)
    
    def browse_dest(self):
        folder = filedialog.askdirectory(title="Select Destination Folder")
        if folder:
            self.current_dest.set(folder)
    
    def cancel_operation(self):
        """Cancel the ongoing copy operation if active."""
        if hasattr(self, 'stop_event') and self.stop_event is not None:
            self.stop_event.set()
            self.status_label.config(text="Cancelling...")
            self.cancel_btn.config(state="disabled")
        else:
            self.status_label.config(text="No operation to cancel.")

    def quit_app(self):
        """Quit the application cleanly."""
        if self.copying:
            if messagebox.askyesno("Confirm Quit", "A copy operation is in progress.\n\nQuit anyway?"):
                self.root.quit()
            # else: user cancelled quit
        else:
            self.root.quit()

    def _update_registry(self, source_path: str, final_dest_path: str):
        """Callback used by the copy worker to update EA Games registry after copy completes.
        final_dest_path should be the full path to the new game folder (with trailing backslash).
        """
        game_name = Path(source_path).name
        reg_key = find_game_key(game_name)
        
        if not reg_key:
            self.status_label.config(text=f"Registry key for '{game_name}' not found.")
            return
        
        success = update_install_dir(reg_key, final_dest_path)
        if success:
            self.status_label.config(text=f"Registry updated: Install Dir = {final_dest_path}")
            self.current_file_var.set("EA Registry updated successfully")
        else:
            self.status_label.config(text="Registry update failed (run as Administrator)")
            self.current_file_var.set("Admin rights required for registry change")

    def _check_ea_processes(self):
        """Check for running EA processes at startup.
        If any are found, inform user and ask if they should be closed.
        """
        if not is_ea_process_running():
            return  # All good

        response = messagebox.askyesno(
            "EA Processes Detected",
            "EA Desktop or EABackgroundService is currently running.\n\n"
            "The game mover cannot safely proceed while they are active.\n\n"
            "Would you like the program to attempt to close them for you?",
            icon="warning"
        )
        
        if response:  # User said Yes
            status = kill_ea_processes()
            messagebox.showinfo("Process Control", status)
            
            # Re-check after attempt
            if is_ea_process_running():
                messagebox.showwarning(
                    "Processes Still Running",
                    "Some EA processes could not be closed.\n"
                    "Please close EA Desktop manually and restart this tool."
                )
                self.root.quit()  # Exit if we still can't proceed
        else:
            messagebox.showinfo(
                "Action Required",
                "Please close EA Desktop and EABackgroundService manually, then restart this tool."
            )
            self.root.quit()

    def start_operation(self):
        source = self.current_source.get()
        dest = self.current_dest.get()
        
        if not source or not dest:
            messagebox.showerror("Error", "Please select both source and destination folders.")
            return
        
        if not Path(source).exists() or not Path(source).is_dir():
            messagebox.showerror("Error", "Source folder does not exist.")
            return
        
        if Path(dest) == Path(source):
            messagebox.showerror("Error", "Source and destination cannot be the same.")
            return
        
        # The selected "Destination Folder" is treated as the *parent*.
        # We create a subfolder with the same name as the source inside it.
        # Example: selecting "D:\Games\Battlefield" as source and "E:\Backups" as dest
        # will result in E:\Backups\Battlefield\... containing the full game.
        dest_parent = Path(dest)
        if not dest_parent.exists():
            try:
                dest_parent.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create destination parent: {e}")
                return
        
        self.copying = True
        self.stop_event = threading.Event()
        self.status_label.config(text="Starting copy...")
        self.current_file_var.set("Preparing file list...")
        self.start_btn.config(state="disabled")
        self.cancel_btn.config(state="normal")
        
        # Registry update will be performed after copy (if enabled) by the worker
        start_copy_thread(
            source, dest, self.copy_var.get(), self, self.stop_event,
            update_registry_callback=self._update_registry
        )

def start_gui():
    """Launch the main GUI window. No console is shown when the file is renamed to .pyw
    or when packaged with PyInstaller --noconsole."""
    root = tk.Tk()
    app = GameMoverApp(root)
    root.mainloop()
