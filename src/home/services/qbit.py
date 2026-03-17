import asyncio
from pprint import pprint

from requests import HTTPError, RequestException, Session

from home.services.docker_handler import create_container, stop_container
from home.utils.constants import QBIT_BASE_URL, QBIT_PASS, QBIT_USER

    
def __get_session() -> Session:
    session = Session()
    session.headers.update({"Origin": QBIT_BASE_URL, "Referer": f"{QBIT_BASE_URL}/"})
    try:
        response = session.post(
            f"{QBIT_BASE_URL}/api/v2/auth/login",
            data={"username": QBIT_USER, "password": QBIT_PASS},
            timeout=10,
        )
        response.raise_for_status()
        if response.text.strip().lower() == "fails.":
            raise RuntimeError("qBittorrent rejected the configured WebUI credentials.")
        return session
    except (HTTPError, RequestException):
        session.close()
        raise


async def add_torrent(torrent_hash: str):
    session = None
    normalized_hash = torrent_hash.strip().lower()
    create_container()

    try:
        await asyncio.sleep(2)
        session = __get_session()

        magnet = f"magnet:?xt=urn:btih:{normalized_hash}"
        response = session.post(
            f"{QBIT_BASE_URL}/api/v2/torrents/add",
            data={"urls": magnet},
            timeout=10,
        )
        response.raise_for_status()

        await asyncio.sleep(3)

        while True:
            torrent = __get_one_torrent(session, normalized_hash)
            pprint(torrent)
            if torrent and torrent[0] is not None and torrent[0] >= 1:
                break
            await asyncio.sleep(3)

        __remove_torrent(session, normalized_hash)
    finally:
        if session is not None:
            session.close()
        stop_container()
    


def __remove_torrent(session: Session, torrent_hash: str):
    response = session.post(
        f"{QBIT_BASE_URL}/api/v2/torrents/delete",
        data={"hashes": torrent_hash, "deleteFiles": False},
        timeout=10,
    )
    response.raise_for_status()


def __get_one_torrent(session: Session, torrent_hash: str):
    try:
        response = session.get(
            f"{QBIT_BASE_URL}/api/v2/torrents/info",
            params={"hashes": torrent_hash},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if not data:
            return None
        
        torrent = data[0]
        return (
            torrent.get("progress"),
            torrent.get("state"),
            torrent.get("content_path"),
            torrent.get("save_path"),
            torrent.get("name")
        )
    except Exception:
        return None
