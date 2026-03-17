import argparse
from home.commands.files import register_file_commands
from home.commands.torrents import register_torrent_commands


def main():
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description="local manager tool")
    groups = parser.add_subparsers(dest="group", required=True)

    register_file_commands(groups)
    register_torrent_commands(groups)

    args: argparse.Namespace = parser.parse_args()
    args.func(args)
