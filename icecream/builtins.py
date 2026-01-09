# -*- coding: utf-8 -*-

#
# IceCream - Never use print() to debug again
#
# Ansgar Grunseid
# grunseid.com
# grunseid@gmail.com
#
# License: MIT
#

from typing import List, Optional, Union
import icecream

builtins = __import__('builtins')


def install(
    ic: Union[str, List[str]] = 'ic',
    configured_ic: Optional[icecream.IceCreamDebugger] = None
) -> None:
    if configured_ic is None:
        configured_ic = icecream.ic

    if isinstance(ic, str):
        aliases = [ic]
    else:
        aliases = ic

    for alias in aliases:
        setattr(builtins, alias, configured_ic)


def uninstall(ic: Union[str, List[str]] = 'ic') -> None:
    if isinstance(ic, str):
        aliases = [ic]
    else:
        aliases = ic

    for alias in aliases:
        delattr(builtins, alias)
