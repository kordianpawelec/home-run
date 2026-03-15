import argparse
from home.commands.files import register_file_commands


def main():
    parser = argparse.ArgumentParser(description="local manager tool")
    groups = parser.add_subparsers(dest="group", required=True)

    register_file_commands(groups)

    args = parser.parse_args()
    args.func(args)

