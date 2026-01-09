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

def run_with_default_ic_alias():
    x = 3
    ic(x)


def run_with_p_custom_alias():
    x = 3
    p(x)


def run_with_d_custom_alias():
    y = 42
    d(y)


def run_with_debug_custom_alias():
    z = 99
    debug(z)
