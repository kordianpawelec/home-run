import asyncio

def register_torrent_commands(sub_group):
    torrents = sub_group.add_parser('torrent')
    torrent_sub = torrents.add_subparsers(dest='command', required=True)

    download_torrent_parser = torrent_sub.add_parser('add', help='add torrent hash')
    download_torrent_parser.add_argument('hash', help='hash torrent')
    download_torrent_parser.set_defaults(func=handle_add)


def handle_add(args):
    from home.services.qbit import add_torrent

    asyncio.run(add_torrent(args.hash))
    
