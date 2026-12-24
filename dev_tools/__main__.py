import argparse
import sys

from .apps import dir_app
from .apps import generate_app
from .apps import impatient_app
from .apps import manual_app
from .apps import nxclass_app
from .apps import statements_app
from .apps import test_app
from .apps import validate_app


def main(argv=None):
    parser = argparse.ArgumentParser(description="NeXus development tools")

    subparsers = parser.add_subparsers(help="Commands", dest="command")

    nxclass_parser = subparsers.add_parser(
        "nxclass", help="Test and documentation for a single NeXus class"
    )
    nxclass_app.nxclass_args(nxclass_parser)
    dir_app.dir_args(nxclass_parser)

    manual_parser = subparsers.add_parser(
        "manual", help="Test and prepare User Manual building"
    )
    manual_app.manual_args(manual_parser)
    dir_app.dir_args(manual_parser)

    impatient_parser = subparsers.add_parser(
        "impatient", help="Prepare Impatient Guide building"
    )
    impatient_app.impatient_args(impatient_parser)
    dir_app.dir_args(impatient_parser)

    nxtest_parser = subparsers.add_parser("nxtest", help="Test definition files")
    test_app.nxtest_args(nxtest_parser)
    dir_app.dir_args(nxtest_parser)

    statements_parser = subparsers.add_parser(
        "statements", help="Check and approve the statements of the NeXus Specification"
    )
    statements_app.statements_args(statements_parser)
    dir_app.dir_args(statements_parser)

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate a data file with the rules of the NeXus Specification",
    )
    validate_app.validate_args(validate_parser)
    dir_app.dir_args(validate_parser)

    generate_parser = subparsers.add_parser(
        "generate", help="Write an HDF5 file with random content, which can be invalid"
    )
    generate_app.generate_args(generate_parser)
    dir_app.dir_args(generate_parser)

    if argv is None:
        argv = sys.argv
    args = parser.parse_args(argv[1:])

    app_exec = {
        "nxclass": nxclass_app.nxclass_exec,
        "manual": manual_app.manual_exec,
        "impatient": impatient_app.impatient_exec,
        "nxtest": test_app.nxtest_exec,
        "statements": statements_app.statements_exec,
        "validate": validate_app.validate_exec,
        "generate": generate_app.generate_exec,
    }.get(args.command)

    if app_exec is None:
        parser.print_help()
        return 1

    dir_app.dir_exec(args)
    return 0 if not app_exec(args) else 1


if __name__ == "__main__":
    sys.exit(main())
