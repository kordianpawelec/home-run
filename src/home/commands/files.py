from home.services.files import open_, delete_, list_, info
from argparse import _SubParsersAction

def register_file_commands(subparsers: _SubParsersAction):
    files = subparsers.add_parser("files")
    files_sub = files.add_subparsers(dest="command", required=True)

    list_parser = files_sub.add_parser('list', help='list all files')
    list_parser.set_defaults(func=handle_list)

    info_parser = files_sub.add_parser('info', help='name of the file')
    info_parser.add_argument('name', type=str)
    info_parser.set_defaults(func=handle_info)

    open_parser = files_sub.add_parser('open', help='open file in vscode')
    open_parser.add_argument('name', help='name of the file to open')
    open_parser.set_defaults(func=handle_open)

    delete_parser = files_sub.add_parser('delete', help='delete files')
    delete_parser.add_argument('name', help='file name to remove')
    delete_parser.set_defaults(func=handle_delete)

def handle_open(args):
    open_(args.name)

def handle_delete(args):
    delete_(args.name)

def handle_info(args):
    info(args.name)

def handle_list(args):
    list_()
