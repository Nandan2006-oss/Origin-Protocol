import os
import shutil

extensions = []
for i in os.listdir():
    
    if os.path.isfile(i):

        _, ext = os.path.splitext(i)

        if ext in extensions:
            shutil.move(i, os.path.join(ext[1:], i))
        else:
            os.makedirs(ext[1:], exist_ok=True)
            extensions.append(ext)
            shutil.move(i, os.path.join(ext[1:], i))