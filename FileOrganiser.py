import os
import shutil
for i in os.listdir():
    if os.path.isfile(i):
        if i.endswith(".py"):
            shutil.move(i, "Python_files")
        elif i.endswith(".txt"):
            shutil.move(i, "Text_files")
        elif i.endswith(".pdf"):
            shutil.move(i, "PDF_files")
        elif i.endswith(".png"):
            shutil.move(i, "Image_files")