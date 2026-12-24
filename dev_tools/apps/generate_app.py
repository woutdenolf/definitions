from pathlib import Path


def generate_args(parser):
    parser.add_argument("file", type=Path, help="The new HDF5 file")


def generate_exec(args):
    # Only this command needs h5py and hypothesis
    from ..nxspec.hdf5 import write_hdf5
    from ..nxspec.random_content import random_content

    write_hdf5(args.file, random_content())
