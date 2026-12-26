"""All code that implements a statement."""

from typing import Dict
from typing import List

from . import check
from . import content
from . import convention
from . import model
from . import nxdl
from . import storage_hdf5

_MODULES = (content, model, nxdl, convention, check, storage_hdf5)


def implementations() -> Dict[str, List[str]]:
    """The names of the functions that implement each statement."""
    return {
        statement_id: functions
        for module in _MODULES
        for statement_id, functions in module.AREA.functions.items()
    }
