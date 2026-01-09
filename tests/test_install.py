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

import unittest

import icecream
from tests.test_icecream import (
    disable_coloring, capture_standard_streams, parse_output_into_pairs)

from tests.install_test_import import (
    run_with_default_ic_alias,
    run_with_p_custom_alias,
    run_with_d_custom_alias,
    run_with_debug_custom_alias,
)


class TestIceCreamInstall(unittest.TestCase):
    def test_install(self):
        icecream.install()
        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_default_ic_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('x', '3')
        icecream.uninstall()  # Clean up builtins.

    def test_uninstall(self):
        try:
            icecream.uninstall()
        except AttributeError:  # Already uninstalled.
            pass

        # NameError: global name 'ic' is not defined.
        with self.assertRaises(NameError):
            run_with_default_ic_alias()

    def test_install_custom_alias_p(self):
        """Test installing ic() with a custom alias 'p'."""
        icecream.install('p')
        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_p_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('x', '3')
        icecream.uninstall('p')  # Clean up builtins.

    def test_install_custom_alias_d(self):
        """Test installing ic() with a custom alias 'd'."""
        icecream.install('d')
        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_d_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('y', '42')
        icecream.uninstall('d')  # Clean up builtins.

    def test_install_custom_alias_long_name(self):
        """Test installing ic() with a longer custom alias 'debug'."""
        icecream.install('debug')
        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_debug_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('z', '99')
        icecream.uninstall('debug')  # Clean up builtins.

    def test_uninstall_custom_alias(self):
        """Test that uninstalling a custom alias works correctly."""
        icecream.install('p')
        icecream.uninstall('p')

        # NameError: global name 'p' is not defined.
        with self.assertRaises(NameError):
            run_with_p_custom_alias()

    def test_install_multiple_aliases_individually(self):
        """Test installing multiple aliases with separate install() calls."""
        icecream.install('p')
        icecream.install('d')
        icecream.install('debug')

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_p_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('x', '3')

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_d_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('y', '42')

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_debug_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('z', '99')

        # Clean up all aliases.
        icecream.uninstall('p')
        icecream.uninstall('d')
        icecream.uninstall('debug')

    def test_install_multiple_aliases_as_list(self):
        """Test installing multiple aliases with a single install() call using a list."""
        icecream.install(['p', 'd', 'debug'])

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_p_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('x', '3')

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_d_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('y', '42')

        with disable_coloring(), capture_standard_streams() as (out, err):
            run_with_debug_custom_alias()
        assert parse_output_into_pairs(out, err, 1)[0][0] == ('z', '99')

        # Clean up all aliases with a single uninstall() call.
        icecream.uninstall(['p', 'd', 'debug'])

    def test_uninstall_multiple_aliases_as_list(self):
        """Test uninstalling multiple aliases with a single uninstall() call."""
        icecream.install(['p', 'd'])
        icecream.uninstall(['p', 'd'])

        # NameError: global name 'p' is not defined.
        with self.assertRaises(NameError):
            run_with_p_custom_alias()

        # NameError: global name 'd' is not defined.
        with self.assertRaises(NameError):
            run_with_d_custom_alias()

    def test_install_with_configured_ic(self):
        """Test installing a custom alias with a configured IceCreamDebugger."""
        from icecream import stderrPrint

        custom_ic = icecream.IceCreamDebugger()
        custom_ic.configureOutput(prefix='custom| ', outputFunction=stderrPrint)

        icecream.install('p', configured_ic=custom_ic)
        with capture_standard_streams() as (out, err):
            run_with_p_custom_alias()
        output = err.getvalue()
        assert output.startswith('custom| ')
        icecream.uninstall('p')  # Clean up builtins.

    def test_install_list_with_configured_ic(self):
        """Test installing multiple aliases with a configured IceCreamDebugger."""
        from icecream import stderrPrint

        custom_ic = icecream.IceCreamDebugger()
        custom_ic.configureOutput(prefix='custom| ', outputFunction=stderrPrint)

        icecream.install(['p', 'd'], configured_ic=custom_ic)

        with capture_standard_streams() as (out, err):
            run_with_p_custom_alias()
        assert err.getvalue().startswith('custom| ')

        with capture_standard_streams() as (out, err):
            run_with_d_custom_alias()
        assert err.getvalue().startswith('custom| ')

        icecream.uninstall(['p', 'd'])  # Clean up builtins.
