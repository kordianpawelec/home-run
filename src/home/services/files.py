from pathlib import Path
from shutil import rmtree
from pprint import pprint

import subprocess

def info(name: str):
    file = Path(name)
    pprint(file.stat())

def list_():
    current_dir = Path().cwd()
    pprint([str(o) for o in current_dir.rglob('*')])

def delete_(name: str):
    __delete_file(name)

def open_(name: str):
    path = Path(name)
    if path.exists():
        subprocess.Popen(
            args=['code', name]
        )

def __delete_file(name: str):
    file = Path(name)
    if not file.exists():
        pprint('file does not exist!')
        return
    if file.is_dir():
        rmtree(file)
    else:
        file.unlink(missing_ok=True)

