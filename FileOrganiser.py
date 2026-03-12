import os
import shutil

for i in os.listdir():

    if os.path.isfile(i):

        _, ext = os.path.splitext(i)

        folder = ext[1:]

        os.makedirs(folder, exist_ok=True)

        shutil.move(i, os.path.join(folder, i))