from argparse import _SubParsersAction

def register_torrent_commands(sub_group: _SubParsersAction):
    torrents = sub_group.add_parser('torrent')
    torrent_sub = torrents.add_subparsers(dest='command', required=True)

    download_torrent_parser = torrent_sub.add_parser('-d', help='add torrent hash')
    download_torrent_parser
    