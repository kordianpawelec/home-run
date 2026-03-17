import base64
import hashlib
import secrets
from pathlib import Path

import docker
from docker.errors import NotFound

from home.utils.constants import (
    CONTAINER_NAME,
    LOCAL_MOVIES,
    LOCAL_QBIT_CONFIG,
    QBIT_IMG,
    QBIT_PORT,
    QBIT_PASS,
    QBIT_USER,
    QBIT_WEBUI_PORT,
)


def _generate_qbit_password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived_key = hashlib.pbkdf2_hmac("sha512", password.encode(), salt, 100000, dklen=64)
    return f"{base64.b64encode(salt).decode()}:{base64.b64encode(derived_key).decode()}"


def _upsert_preference(lines: list[str], key: str, value: str) -> list[str]:
    preferences_header = "[Preferences]"
    entry = f"{key}={value}"

    if preferences_header not in lines:
        if lines and lines[-1] != "":
            lines.append("")
        lines.append(preferences_header)
        lines.append(entry)
        return lines

    updated_lines: list[str] = []
    in_preferences = False
    inserted = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_preferences and not inserted:
                updated_lines.append(entry)
                inserted = True
            in_preferences = stripped == preferences_header
            updated_lines.append(line)
            continue

        if in_preferences and line.startswith(f"{key}="):
            if not inserted:
                updated_lines.append(entry)
                inserted = True
            continue

        updated_lines.append(line)

    if in_preferences and not inserted:
        updated_lines.append(entry)

    return updated_lines


def _sync_qbit_config() -> None:
    config_root = Path(LOCAL_QBIT_CONFIG)
    config_root.mkdir(parents=True, exist_ok=True)

    qbit_dir = config_root / "qBittorrent"
    qbit_dir.mkdir(parents=True, exist_ok=True)

    config_path = qbit_dir / "qBittorrent.conf"
    if config_path.exists():
        lines = config_path.read_text(encoding="utf-8").splitlines()
    else:
        lines = []

    password_hash = _generate_qbit_password_hash(QBIT_PASS)
    updates = {
        r"WebUI\Address": "*",
        r"WebUI\Port": str(QBIT_WEBUI_PORT),
        r"WebUI\ServerDomains": "*",
        r"WebUI\Username": QBIT_USER,
        r"WebUI\Password_PBKDF2": f'"@ByteArray({password_hash})"',
    }

    for key, value in updates.items():
        lines = _upsert_preference(lines, key, value)

    config_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def create_container(
    image=QBIT_IMG,
    volumes={
        LOCAL_QBIT_CONFIG: {"bind": "/config", "mode": "rw"},
        LOCAL_MOVIES: {"bind": "/downloads", "mode": "rw"},
    },
    ports=QBIT_PORT,
    name=CONTAINER_NAME,
    detach=True,
):
    _sync_qbit_config()
    docker_client = docker.from_env()
    try:
        existing_container = docker_client.containers.get(name)
    except NotFound:
        existing_container = None

    if existing_container is not None:
        existing_container.remove(force=True)

    docker_client.containers.run(
        image=image,
        volumes=volumes,
        ports=ports,
        name=name,
        environment={"WEBUI_PORT": str(QBIT_WEBUI_PORT), "TORRENTING_PORT": "6881"},
        detach=detach,
    )

    
def stop_container(name: str = CONTAINER_NAME):
    docker_client = docker.from_env()
    try:
        container = docker_client.containers.get(name)
    except NotFound:
        return

    container.stop()
    container.remove()

def is_running(container_name: str):
    docker_client = docker.from_env()
    try:
        container = docker_client.containers.get(container_name)
        return container.status == "running"
    except Exception:
        return False
