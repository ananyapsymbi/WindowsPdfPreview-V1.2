import os
import sys
import ctypes
import win32api
import win32con
import subprocess
import tkinter as tk
from tkinter import messagebox

# The official native Windows PDF Thumbnail Provider Handler GUID
NATIVE_PDF_PREVIEW_GUID = "{FFE2A43C-56B9-43c9-9A7B-320D10AF7538}"

# Target Windows registry path for processing file extensions via shell
REG_BASE = r".pdf\ShellEx"
REG_SUBKEY = r"{E357FCCD-A995-4576-B01F-234630154E96}"
FULL_PATH = f"{REG_BASE}\\{REG_SUBKEY}"

def is_admin():
    """Checks if the script is running with elevated administrative rights."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def run_as_admin():
    """Reruns the program and forces Windows to prompt the user with a UAC admin popup."""
    try:
        script = os.path.abspath(sys.argv[0])
        params = " ".join(sys.argv[1:])
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}" {params}', None, 1)
    except Exception as e:
        messagebox.showerror("UAC Error", f"Failed to elevate privileges: {e}")
    sys.exit(0)

def force_refresh_explorer():
    """Safely terminates and re-initializes Windows Explorer to flush icon cache."""
    try:
        # Taskkill can sometimes throw errors if explorer takes too long to shut down
        subprocess.run("taskkill /f /im explorer.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Start explorer completely disconnected from our script process
        subprocess.Popen("explorer.exe", shell=True)
        return True
    except Exception:
        return False

def enable_previews():
    """Hooks the native Windows PDF engine directly into File Explorer."""
    if not is_admin():
        run_as_admin()
        
    try:
        # Step-by-step registry tree creation to avoid errors
        base_key = win32api.RegCreateKeyEx(win32con.HKEY_CLASSES_ROOT, REG_BASE, win32con.KEY_WRITE)[0]
        win32api.RegCloseKey(base_key)
        
        # Set the subkey handler value
        key = win32api.RegCreateKeyEx(win32con.HKEY_CLASSES_ROOT, FULL_PATH, win32con.KEY_WRITE)[0]
        win32api.RegSetValueEx(key, "", 0, win32con.REG_SZ, NATIVE_PDF_PREVIEW_GUID)
        win32api.RegCloseKey(key)
        
        force_refresh_explorer()
        messagebox.showinfo("Success", "🚀 PDF Icon Previews have been ENABLED!\n\nWindows Explorer has restarted to apply changes instantly.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to modify system registry:\n{str(e)}")

def disable_previews():
    """Deletes the registry configuration to revert back to default file icons."""
    if not is_admin():
        run_as_admin()
        
    try:
        win32api.RegDeleteKey(win32con.HKEY_CLASSES_ROOT, FULL_PATH)
        force_refresh_explorer()
        messagebox.showinfo("Success", "❌ PDF Previews have been DISABLED.\n\nFiles reverted back to original default icons.")
    except Exception as e:
        if "The system cannot find the file specified" in str(e):
            messagebox.showinfo("Notice", "Previews are already disabled. No action needed.")
        else:
            messagebox.showerror("Error", f"Failed to clear system registry:\n{str(e)}")

def build_gui():
    """Constructs a responsive, modern Tkinter GUI layout."""
    root = tk.Tk()
    root.title("winpdfprv - PDF Thumbnail Fixer")
    root.geometry("420x260")
    root.resizable(False, False)
    root.configure(bg="#f8f9fa")

    # Header section
    header = tk.Label(
        root, 
        text="Windows PDF Thumbnail Activator", 
        font=("Segoe UI", 14, "bold"), 
        bg="#f8f9fa", 
        fg="#212529"
    )
    header.pack(pady=(20, 10))

    description = tk.Label(
        root, 
        text="Instantly convert boring generic PDF icons into live visual\npreviews of their first page inside Windows File Explorer.", 
        font=("Segoe UI", 9), 
        bg="#f8f9fa", 
        fg="#6c757d",
        justify="center"
    )
    description.pack(pady=(0, 20))

    # Action buttons
    btn_enable = tk.Button(
        root, 
        text="🚀 Enable PDF Previews", 
        font=("Segoe UI", 11, "bold"), 
        bg="#0078d4", 
        fg="white", 
        activebackground="#005a9e", 
        activeforeground="white",
        cursor="hand2", 
        command=enable_previews,
        bd=0, 
        padx=20, 
        pady=10
    )
    btn_enable.pack(pady=5)

    btn_disable = tk.Button(
        root, 
        text="Restore Default Icons", 
        font=("Segoe UI", 9), 
        bg="#e2e6ea", 
        fg="#495057", 
        activebackground="#dae0e5", 
        cursor="hand2", 
        command=disable_previews,
        bd=0, 
        padx=12, 
        pady=6
    )
    btn_disable.pack(pady=10)

    # Footer note
    footer = tk.Label(
        root, 
        text="Requires temporary Windows Administrator privileges to write system keys.", 
        font=("Segoe UI", 7, "italic"), 
        bg="#f8f9fa", 
        fg="#adb5bd"
    )
    footer.pack(side="bottom", pady=10)

    root.mainloop()

if __name__ == "__main__":
    build_gui()
