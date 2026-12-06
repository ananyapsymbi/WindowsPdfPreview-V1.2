# WindowsPdfPreview-V1.2

forces windows explorer to actually show the first page of your pdfs instead of those ugly chrome/edge/acrobat icons. 

messes with the windows registry to hook up the native pdf thumbnail engine and kills `explorer.exe` for a second so the cache resets. don't panic when your taskbar blinks.

### files
* **`cycog.py`** - overrides stuff in your local user registry (`HKCU`). use this one if you don't have admin rights or just don't want UAC popups yelling at you.
* **`aight.py`** - writes straight to `HKCR` for the whole machine. asks for admin. 

### setup & run
you need python and `pywin32`. 

```bash
pip install pywin32
python cycog.py
```
*(or run `python aight.py` if you wanna do it system-wide)*

hit the button to turn it on. hit the other button if you hate it and want your boring icons back. make sure your folder view is set to medium/large icons or you won't see anything.
