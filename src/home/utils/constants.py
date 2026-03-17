import os
import json
from dotenv import load_dotenv

load_dotenv()


LOCAL_MOVIES = os.getenv("LOCAL_MOVIES")
QBIT_PORT = json.loads(os.getenv("QBIT_PORT"))
LOCAL_QBIT_CONFIG = os.getenv("LOCAL_QBIT_CONFIG")
QBIT_IMG = "lscr.io/linuxserver/qbittorrent:latest"