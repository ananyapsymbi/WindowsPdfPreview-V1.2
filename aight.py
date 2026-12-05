import os
import sys
import ctypes
import win32api
import win32con
import subprocess
import tkinter as tk
from tkinter import messagebox

# Official Microsoft Native PDF Thumbnail Extraction Engine
THUMB_GUID = "{FFE2A43C-56B9-43c9-9A7B-320D10AF7538}"
SHELLEX_KEY = r"ShellEx\{E357FCCD-A995-4576-B01F-234630154E96}"

def get_current_pdf_progids():
    """
    Queries the system to isolate user choices and core app tags.
    """
    progids = [".pdf"] # Root fallback
    
    # Query the user profile's direct app choice setting
    user_choice_path = r"Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.pdf\UserChoice"
    try:
        key = win32api.RegOpenKeyEx(win32con.HKEY_CURRENT_USER, user_choice_path, 0, win32con.KEY_READ)
        progid, _ = win32api.RegQueryValueEx(key, "ProgId")
        win32api.RegCloseKey(key)
        if progid and progid not in progids:
            progids.append(progid)
    except:
        pass

    # Standard browser baseline array
    common_handlers = ["ChromeHTML", "MSEdgePDF", "Acrobat.Document.BR", "Acrobat.Document.DC", "FoxitReader.Document", "BraveHTML", "OperaHTM"]
    for handler in common_handlers:
        if handler not in progids:
            progids.append(handler)
            
    return progids

def force_refresh_explorer():
    """Wipes out cached icon data in memory and restarts the File Explorer system UI."""
    try:
        subprocess.run("taskkill /f /im explorer.exe", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Flush the system cache using low-level shell API notification
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None) 
        subprocess.Popen("explorer.exe", shell=True)
    except:
        pass

def enable_previews():
    target_progids = get_current_pdf_progids()
    success_count = 0

    for progid in target_progids:
        # Bypassing HKCR by writing straight into the HKCU Software profile tree
        full_registry_path = f"Software\\Classes\\{progid}\\{SHELLEX_KEY}"
        try:
            key = win32api.RegCreateKeyEx(win32con.HKEY_CURRENT_USER, full_registry_path, win32con.KEY_WRITE)
            win32api.RegSetValueEx(key, "", 0, win32con.REG_SZ, THUMB_GUID)
            win32api.RegCloseKey(key)
            success_count += 1
        except Exception:
            continue

    if success_count > 0:
        force_refresh_explorer()
        messagebox.showinfo("Success", "Force Overwrite Complete!\n\nUser profile overrides successfully deployed. Previews are now live.")
    else:
        messagebox.showerror("Registry Error", "Windows security layer completely rejected user profile access.")

def disable_previews():
    target_progids = get_current_pdf_progids()
    removed_count = 0

    for progid in target_progids:
        full_registry_path = f"Software\\Classes\\{progid}\\{SHELLEX_KEY}"
        try:
            win32api.RegDeleteKey(win32con.HKEY_CURRENT_USER, full_registry_path)
            removed_count += 1
        except:
            continue

    force_refresh_explorer()
    messagebox.showinfo("Disabled", "Overwrites cleared. Restored original browser icons.")

def build_gui():
    root = tk.Tk()
    root.title("cycog - User Profile PDF Overwriter")
    root.geometry("400x240")
    root.resizable(False, False)
    root.configure(bg="#111111")

    header = tk.Label(root, text="System PDF Icon Overwriter", font=("Segoe UI", 14, "bold"), bg="#111111", fg="#ffffff")
    header.pack(pady=15)

    desc = tk.Label(root, text="Forces Windows Explorer to bypass browser/app static icons\nand render real first-page image thumbnails instead.", font=("Segoe UI", 9), bg="#111111", fg="#aaaaaa")
    desc.pack(pady=5)

    btn_enable = tk.Button(root, text="💥 Force Overwrite to Previews", font=("Segoe UI", 11, "bold"), bg="#0078d4", fg="white", bd=0, padx=15, pady=8, cursor="hand2", command=enable_previews)
    btn_enable.pack(pady=15)

    btn_disable = tk.Button(root, text="Restore Default App Icons", font=("Segoe UI", 9), bg="#222222", fg="#cccccc", bd=0, padx=10, pady=5, cursor="hand2", command=disable_previews)
    btn_disable.pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    build_gui()
