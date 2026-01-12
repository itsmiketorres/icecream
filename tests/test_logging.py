# -*- coding: utf-8 -*-

#
# IceCream - Never use print() to debug again
#
# License: MIT
#

"""
Test suite for the IceCream logging module.

Tests are organized by component:
- LogLevel: Enum comparison and ordering
- LevelFormatter: Level name and color formatting
- TimestampFormatter: Timestamp formatting
- AttributeFormatter: Custom attribute formatting
- LogFormatter: Combined log message formatting
- BoundAttributes: Attribute binding and merging
- LevelFilter: Level-based filtering
- OutputHandler: Output writing
- IceCreamLogger: Full integration tests
"""

import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from icecream.logging import (
    LogLevel,
    Colors,
    LevelFormatter,
    TimestampFormatter,
    AttributeFormatter,
    LogFormatter,
    BoundAttributes,
    LevelFilter,
    OutputHandler,
    IceCreamLogger,
    logger,
)


class TestLogLevel(unittest.TestCase):
    """Tests for LogLevel enum."""

    def test_level_values(self):
        """Test that log levels have expected numeric values."""
        self.assertEqual(LogLevel.DEBUG.value, 10)
        self.assertEqual(LogLevel.INFO.value, 20)
        self.assertEqual(LogLevel.WARNING.value, 30)
        self.assertEqual(LogLevel.ERROR.value, 40)
        self.assertEqual(LogLevel.CRITICAL.value, 50)

    def test_level_ordering_less_than(self):
        """Test less than comparison between levels."""
        self.assertTrue(LogLevel.DEBUG < LogLevel.INFO)
        self.assertTrue(LogLevel.INFO < LogLevel.WARNING)
        self.assertTrue(LogLevel.WARNING < LogLevel.ERROR)
        self.assertTrue(LogLevel.ERROR < LogLevel.CRITICAL)
        self.assertFalse(LogLevel.CRITICAL < LogLevel.DEBUG)

    def test_level_ordering_less_than_or_equal(self):
        """Test less than or equal comparison between levels."""
        self.assertTrue(LogLevel.DEBUG <= LogLevel.DEBUG)
        self.assertTrue(LogLevel.DEBUG <= LogLevel.INFO)
        self.assertFalse(LogLevel.INFO <= LogLevel.DEBUG)

    def test_level_ordering_greater_than(self):
        """Test greater than comparison between levels."""
        self.assertTrue(LogLevel.CRITICAL > LogLevel.ERROR)
        self.assertTrue(LogLevel.ERROR > LogLevel.WARNING)
        self.assertFalse(LogLevel.DEBUG > LogLevel.INFO)

    def test_level_ordering_greater_than_or_equal(self):
        """Test greater than or equal comparison between levels."""
        self.assertTrue(LogLevel.ERROR >= LogLevel.ERROR)
        self.assertTrue(LogLevel.CRITICAL >= LogLevel.DEBUG)
        self.assertFalse(LogLevel.DEBUG >= LogLevel.INFO)

    def test_level_comparison_with_non_level_returns_not_implemented(self):
        """Test that comparison with non-LogLevel returns NotImplemented."""
        self.assertEqual(LogLevel.DEBUG.__lt__(10), NotImplemented)
        self.assertEqual(LogLevel.DEBUG.__le__("DEBUG"), NotImplemented)
        self.assertEqual(LogLevel.DEBUG.__gt__(None), NotImplemented)
        self.assertEqual(LogLevel.DEBUG.__ge__([]), NotImplemented)


class TestLevelFormatter(unittest.TestCase):
    """Tests for LevelFormatter component."""

    def setUp(self):
        self.formatter = LevelFormatter()

    def test_get_name_returns_padded_names(self):
        """Test that level names are padded for alignment."""
        self.assertEqual(self.formatter.get_name(LogLevel.DEBUG), 'DEBUG   ')
        self.assertEqual(self.formatter.get_name(LogLevel.INFO), 'INFO    ')
        self.assertEqual(self.formatter.get_name(LogLevel.WARNING), 'WARNING ')
        self.assertEqual(self.formatter.get_name(LogLevel.ERROR), 'ERROR   ')
        self.assertEqual(self.formatter.get_name(LogLevel.CRITICAL), 'CRITICAL')

    def test_all_level_names_same_length(self):
        """Test that all level names have the same length for alignment."""
        names = [self.formatter.get_name(level) for level in LogLevel]
        lengths = [len(name) for name in names]
        self.assertEqual(len(set(lengths)), 1)

    def test_get_color_returns_expected_colors(self):
        """Test that each level has a distinct color."""
        self.assertEqual(self.formatter.get_color(LogLevel.DEBUG), Colors.BRIGHT_CYAN)
        self.assertEqual(self.formatter.get_color(LogLevel.INFO), Colors.BRIGHT_GREEN)
        self.assertEqual(self.formatter.get_color(LogLevel.WARNING), Colors.BRIGHT_YELLOW)
        self.assertEqual(self.formatter.get_color(LogLevel.ERROR), Colors.BRIGHT_RED)
        self.assertIn(Colors.BG_RED, self.formatter.get_color(LogLevel.CRITICAL))

    def test_format_with_colorize_true(self):
        """Test formatting with colors enabled."""
        result = self.formatter.format(LogLevel.INFO, colorize=True)
        self.assertIn(Colors.BRIGHT_GREEN, result)
        self.assertIn(Colors.RESET, result)
        self.assertIn('INFO', result)

    def test_format_with_colorize_false(self):
        """Test formatting with colors disabled."""
        result = self.formatter.format(LogLevel.INFO, colorize=False)
        self.assertNotIn(Colors.BRIGHT_GREEN, result)
        self.assertNotIn(Colors.RESET, result)
        self.assertEqual(result, 'INFO    ')


class TestTimestampFormatter(unittest.TestCase):
    """Tests for TimestampFormatter component."""

    def setUp(self):
        self.formatter = TimestampFormatter()

    def test_format_uses_current_time_when_none(self):
        """Test that format uses current time when no datetime provided."""
        result = self.formatter.format(colorize=False)
        # Should contain date-like format
        self.assertRegex(result, r'\d{4}-\d{2}-\d{2}')

    def test_format_with_specific_datetime(self):
        """Test formatting a specific datetime."""
        dt = datetime(2024, 6, 15, 14, 30, 45, 123456)
        result = self.formatter.format(dt, colorize=False)
        self.assertEqual(result, '2024-06-15 14:30:45.123')

    def test_format_truncates_to_milliseconds(self):
        """Test that microseconds are truncated to milliseconds."""
        dt = datetime(2024, 1, 1, 0, 0, 0, 999999)
        result = self.formatter.format(dt, colorize=False)
        # Should end with .999, not .999999
        self.assertTrue(result.endswith('.999'))

    def test_format_with_colorize_true(self):
        """Test formatting with colors enabled."""
        dt = datetime(2024, 1, 1, 12, 0, 0, 0)
        result = self.formatter.format(dt, colorize=True)
        self.assertIn(Colors.DIM, result)
        self.assertIn(Colors.RESET, result)

    def test_format_with_colorize_false(self):
        """Test formatting with colors disabled."""
        dt = datetime(2024, 1, 1, 12, 0, 0, 0)
        result = self.formatter.format(dt, colorize=False)
        self.assertNotIn(Colors.DIM, result)
        self.assertNotIn(Colors.RESET, result)

    def test_custom_format_string(self):
        """Test using a custom format string."""
        formatter = TimestampFormatter(fmt='%H:%M:%S.%f')
        dt = datetime(2024, 1, 1, 14, 30, 45, 123456)
        result = formatter.format(dt, colorize=False)
        self.assertEqual(result, '14:30:45.123')


class TestAttributeFormatter(unittest.TestCase):
    """Tests for AttributeFormatter component."""

    def setUp(self):
        self.formatter = AttributeFormatter()

    def test_format_empty_attrs_returns_empty_string(self):
        """Test that empty attributes return empty string."""
        result = self.formatter.format({}, colorize=False)
        self.assertEqual(result, '')

    def test_format_single_attribute(self):
        """Test formatting a single attribute."""
        result = self.formatter.format({'key': 'value'}, colorize=False)
        self.assertEqual(result, " [key='value']")

    def test_format_multiple_attributes(self):
        """Test formatting multiple attributes."""
        result = self.formatter.format({'a': 1, 'b': 'two'}, colorize=False)
        self.assertIn('a=1', result)
        self.assertIn("b='two'", result)
        self.assertTrue(result.startswith(' ['))
        self.assertTrue(result.endswith(']'))

    def test_format_with_various_types(self):
        """Test formatting attributes of various types."""
        attrs = {
            'string': 'hello',
            'int': 42,
            'float': 3.14,
            'bool': True,
            'none': None,
        }
        result = self.formatter.format(attrs, colorize=False)
        self.assertIn("string='hello'", result)
        self.assertIn('int=42', result)
        self.assertIn('float=3.14', result)
        self.assertIn('bool=True', result)
        self.assertIn('none=None', result)

    def test_format_with_colorize_true(self):
        """Test formatting with colors enabled."""
        result = self.formatter.format({'key': 'value'}, colorize=True)
        self.assertIn(Colors.BRIGHT_BLUE, result)
        self.assertIn(Colors.RESET, result)

    def test_format_with_colorize_false(self):
        """Test formatting with colors disabled."""
        result = self.formatter.format({'key': 'value'}, colorize=False)
        self.assertNotIn(Colors.BRIGHT_BLUE, result)


class TestLogFormatter(unittest.TestCase):
    """Tests for LogFormatter component."""

    def setUp(self):
        self.formatter = LogFormatter()

    def test_format_includes_all_components(self):
        """Test that format includes timestamp, level, message, and attributes."""
        result = self.formatter.format(
            level=LogLevel.INFO,
            message='Test message',
            attrs={'key': 'value'},
            include_timestamp=True,
            colorize=False,
        )
        self.assertIn('INFO', result)
        self.assertIn('Test message', result)
        self.assertIn("key='value'", result)
        # Check for timestamp format
        self.assertRegex(result, r'\d{4}-\d{2}-\d{2}')

    def test_format_without_timestamp(self):
        """Test formatting without timestamp."""
        result = self.formatter.format(
            level=LogLevel.INFO,
            message='Test',
            attrs={},
            include_timestamp=False,
            colorize=False,
        )
        # Should not have date format
        self.assertNotRegex(result, r'\d{4}-\d{2}-\d{2}')

    def test_format_without_attributes(self):
        """Test formatting without attributes."""
        result = self.formatter.format(
            level=LogLevel.INFO,
            message='Test',
            attrs={},
            include_timestamp=False,
            colorize=False,
        )
        self.assertNotIn('[', result)
        self.assertNotIn(']', result)

    def test_custom_format_string(self):
        """Test using a custom format string."""
        formatter = LogFormatter(format_string='{level}: {message}')
        result = formatter.format(
            level=LogLevel.ERROR,
            message='Error occurred',
            attrs={},
            include_timestamp=False,
            colorize=False,
        )
        self.assertEqual(result, 'ERROR   : Error occurred')

    def test_format_uses_injected_formatters(self):
        """Test that injected formatters are used."""
        mock_level_formatter = Mock()
        mock_level_formatter.format.return_value = 'CUSTOM_LEVEL'

        formatter = LogFormatter(
            format_string='{level} {message}',
            level_formatter=mock_level_formatter,
        )
        result = formatter.format(
            level=LogLevel.INFO,
            message='Test',
            attrs={},
            include_timestamp=False,
            colorize=False,
        )
        self.assertIn('CUSTOM_LEVEL', result)
        mock_level_formatter.format.assert_called_once()


class TestBoundAttributes(unittest.TestCase):
    """Tests for BoundAttributes component."""

    def test_init_with_no_attrs(self):
        """Test initialization with no attributes."""
        bound = BoundAttributes()
        self.assertEqual(bound.attrs, {})

    def test_init_with_attrs(self):
        """Test initialization with attributes."""
        bound = BoundAttributes({'key': 'value'})
        self.assertEqual(bound.attrs, {'key': 'value'})

    def test_attrs_returns_copy(self):
        """Test that attrs property returns a copy, not the original."""
        bound = BoundAttributes({'key': 'value'})
        attrs = bound.attrs
        attrs['new_key'] = 'new_value'
        self.assertNotIn('new_key', bound.attrs)

    def test_merge_with_empty_call_attrs(self):
        """Test merging with empty call-time attributes."""
        bound = BoundAttributes({'a': 1, 'b': 2})
        result = bound.merge({})
        self.assertEqual(result, {'a': 1, 'b': 2})

    def test_merge_with_new_call_attrs(self):
        """Test merging with new call-time attributes."""
        bound = BoundAttributes({'a': 1})
        result = bound.merge({'b': 2})
        self.assertEqual(result, {'a': 1, 'b': 2})

    def test_merge_call_attrs_override_bound(self):
        """Test that call-time attributes override bound attributes."""
        bound = BoundAttributes({'key': 'original'})
        result = bound.merge({'key': 'override'})
        self.assertEqual(result, {'key': 'override'})

    def test_bind_creates_new_instance(self):
        """Test that bind creates a new instance."""
        original = BoundAttributes({'a': 1})
        new = original.bind(b=2)
        self.assertIsNot(original, new)
        self.assertEqual(original.attrs, {'a': 1})
        self.assertEqual(new.attrs, {'a': 1, 'b': 2})

    def test_bind_override_existing_attr(self):
        """Test that bind can override existing attributes."""
        original = BoundAttributes({'key': 'original'})
        new = original.bind(key='new')
        self.assertEqual(original.attrs, {'key': 'original'})
        self.assertEqual(new.attrs, {'key': 'new'})

    def test_chained_binds(self):
        """Test chaining multiple bind calls."""
        bound = BoundAttributes()
        result = bound.bind(a=1).bind(b=2).bind(c=3)
        self.assertEqual(result.attrs, {'a': 1, 'b': 2, 'c': 3})


class TestLevelFilter(unittest.TestCase):
    """Tests for LevelFilter component."""

    def test_default_level_is_debug(self):
        """Test that default minimum level is DEBUG."""
        filter = LevelFilter()
        self.assertEqual(filter.min_level, LogLevel.DEBUG)

    def test_custom_min_level(self):
        """Test setting a custom minimum level."""
        filter = LevelFilter(LogLevel.WARNING)
        self.assertEqual(filter.min_level, LogLevel.WARNING)

    def test_should_log_at_min_level(self):
        """Test that messages at minimum level are logged."""
        filter = LevelFilter(LogLevel.INFO)
        self.assertTrue(filter.should_log(LogLevel.INFO))

    def test_should_log_above_min_level(self):
        """Test that messages above minimum level are logged."""
        filter = LevelFilter(LogLevel.INFO)
        self.assertTrue(filter.should_log(LogLevel.WARNING))
        self.assertTrue(filter.should_log(LogLevel.ERROR))
        self.assertTrue(filter.should_log(LogLevel.CRITICAL))

    def test_should_not_log_below_min_level(self):
        """Test that messages below minimum level are not logged."""
        filter = LevelFilter(LogLevel.WARNING)
        self.assertFalse(filter.should_log(LogLevel.DEBUG))
        self.assertFalse(filter.should_log(LogLevel.INFO))

    def test_all_levels_logged_at_debug(self):
        """Test that all levels are logged when min is DEBUG."""
        filter = LevelFilter(LogLevel.DEBUG)
        for level in LogLevel:
            self.assertTrue(filter.should_log(level))

    def test_only_critical_logged_at_critical(self):
        """Test that only CRITICAL is logged when min is CRITICAL."""
        filter = LevelFilter(LogLevel.CRITICAL)
        self.assertFalse(filter.should_log(LogLevel.DEBUG))
        self.assertFalse(filter.should_log(LogLevel.INFO))
        self.assertFalse(filter.should_log(LogLevel.WARNING))
        self.assertFalse(filter.should_log(LogLevel.ERROR))
        self.assertTrue(filter.should_log(LogLevel.CRITICAL))


class TestOutputHandler(unittest.TestCase):
    """Tests for OutputHandler component."""

    def test_write_with_custom_function(self):
        """Test writing with a custom output function."""
        output = []
        handler = OutputHandler(output_function=lambda msg: output.append(msg))
        handler.write('Test message')
        self.assertEqual(output, ['Test message'])

    def test_write_multiple_messages(self):
        """Test writing multiple messages."""
        output = []
        handler = OutputHandler(output_function=lambda msg: output.append(msg))
        handler.write('Message 1')
        handler.write('Message 2')
        self.assertEqual(output, ['Message 1', 'Message 2'])

    @patch('sys.stderr')
    def test_default_output_writes_to_stderr(self, mock_stderr):
        """Test that default output writes to stderr."""
        handler = OutputHandler()
        # This will print to stderr
        handler.write('Test')
        # We can't easily capture this without more mocking,
        # but we verify no exception is raised


class TestIceCreamLogger(unittest.TestCase):
    """Integration tests for IceCreamLogger."""

    def setUp(self):
        self.output = []
        self.logger = IceCreamLogger(
            output_function=lambda msg: self.output.append(msg),
            colorize=False,
        )

    def test_basic_info_logging(self):
        """Test basic info level logging."""
        self.logger.info('Test message')
        self.assertEqual(len(self.output), 1)
        self.assertIn('INFO', self.output[0])
        self.assertIn('Test message', self.output[0])

    def test_all_log_levels(self):
        """Test all log level methods."""
        self.logger.debug('Debug')
        self.logger.info('Info')
        self.logger.warning('Warning')
        self.logger.error('Error')
        self.logger.critical('Critical')
        self.assertEqual(len(self.output), 5)
        self.assertIn('DEBUG', self.output[0])
        self.assertIn('INFO', self.output[1])
        self.assertIn('WARNING', self.output[2])
        self.assertIn('ERROR', self.output[3])
        self.assertIn('CRITICAL', self.output[4])

    def test_log_with_custom_level(self):
        """Test the generic log method."""
        self.logger.log(LogLevel.WARNING, 'Custom level')
        self.assertIn('WARNING', self.output[0])

    def test_logging_with_attributes(self):
        """Test logging with custom attributes."""
        self.logger.info('Message', key='value', count=42)
        self.assertIn("key='value'", self.output[0])
        self.assertIn('count=42', self.output[0])

    def test_level_filtering(self):
        """Test that messages below minimum level are filtered."""
        logger = IceCreamLogger(
            level=LogLevel.WARNING,
            output_function=lambda msg: self.output.append(msg),
            colorize=False,
        )
        logger.debug('Debug')
        logger.info('Info')
        logger.warning('Warning')
        logger.error('Error')
        self.assertEqual(len(self.output), 2)
        self.assertIn('WARNING', self.output[0])
        self.assertIn('ERROR', self.output[1])

    def test_set_level(self):
        """Test changing the minimum level."""
        self.logger.info('Before')
        self.logger.set_level(LogLevel.ERROR)
        self.logger.info('After')
        self.logger.error('Error')
        self.assertEqual(len(self.output), 2)
        self.assertIn('Before', self.output[0])
        self.assertIn('Error', self.output[1])

    def test_disable_and_enable(self):
        """Test disabling and enabling the logger."""
        self.logger.info('Before disable')
        self.logger.disable()
        self.logger.info('While disabled')
        self.logger.enable()
        self.logger.info('After enable')
        self.assertEqual(len(self.output), 2)
        self.assertIn('Before disable', self.output[0])
        self.assertIn('After enable', self.output[1])

    def test_include_timestamp_false(self):
        """Test logging without timestamps."""
        logger = IceCreamLogger(
            output_function=lambda msg: self.output.append(msg),
            include_timestamp=False,
            colorize=False,
        )
        logger.info('No timestamp')
        # Should not contain date format
        self.assertNotRegex(self.output[0], r'\d{4}-\d{2}-\d{2}')


class TestIceCreamLoggerBinding(unittest.TestCase):
    """Tests for IceCreamLogger bind() functionality."""

    def setUp(self):
        self.output = []
        self.logger = IceCreamLogger(
            output_function=lambda msg: self.output.append(msg),
            colorize=False,
        )

    def test_bind_creates_new_logger(self):
        """Test that bind creates a new logger instance."""
        child = self.logger.bind(service='test')
        self.assertIsNot(self.logger, child)

    def test_bind_includes_bound_attrs_in_output(self):
        """Test that bound attributes appear in log output."""
        child = self.logger.bind(service='auth')
        child.info('Test')
        self.assertIn("service='auth'", self.output[0])

    def test_bind_multiple_attrs(self):
        """Test binding multiple attributes."""
        child = self.logger.bind(service='auth', version='1.0', env='prod')
        child.info('Test')
        self.assertIn("service='auth'", self.output[0])
        self.assertIn("version='1.0'", self.output[0])
        self.assertIn("env='prod'", self.output[0])

    def test_bind_preserves_parent_attrs(self):
        """Test that child loggers preserve parent attributes."""
        parent = self.logger.bind(service='auth')
        child = parent.bind(component='db')
        child.info('Test')
        self.assertIn("service='auth'", self.output[0])
        self.assertIn("component='db'", self.output[0])

    def test_bind_does_not_affect_parent(self):
        """Test that binding does not modify the parent logger."""
        parent = self.logger.bind(service='auth')
        parent.bind(component='db')
        parent.info('Test')
        self.assertIn("service='auth'", self.output[0])
        self.assertNotIn('component', self.output[0])

    def test_bind_chaining(self):
        """Test chaining multiple bind calls."""
        child = self.logger.bind(a=1).bind(b=2).bind(c=3)
        child.info('Test')
        self.assertIn('a=1', self.output[0])
        self.assertIn('b=2', self.output[0])
        self.assertIn('c=3', self.output[0])

    def test_call_attrs_override_bound_attrs(self):
        """Test that call-time attributes override bound attributes."""
        child = self.logger.bind(env='prod')
        child.info('Test', env='staging')
        self.assertIn("env='staging'", self.output[0])
        self.assertNotIn("env='prod'", self.output[0])

    def test_call_attrs_merge_with_bound_attrs(self):
        """Test that call-time and bound attributes are merged."""
        child = self.logger.bind(service='auth')
        child.info('Test', request_id='123')
        self.assertIn("service='auth'", self.output[0])
        self.assertIn("request_id='123'", self.output[0])

    def test_sibling_loggers_independent(self):
        """Test that sibling loggers have independent bound attributes."""
        db_logger = self.logger.bind(component='database')
        cache_logger = self.logger.bind(component='cache')

        db_logger.info('DB message')
        cache_logger.info('Cache message')

        self.assertIn("component='database'", self.output[0])
        self.assertIn("component='cache'", self.output[1])

    def test_deeply_nested_binding(self):
        """Test deeply nested bind hierarchies."""
        level1 = self.logger.bind(layer='api')
        level2 = level1.bind(version='v2')
        level3 = level2.bind(resource='users')
        level4 = level3.bind(action='create')

        level4.info('Deep')

        self.assertIn("layer='api'", self.output[0])
        self.assertIn("version='v2'", self.output[0])
        self.assertIn("resource='users'", self.output[0])
        self.assertIn("action='create'", self.output[0])

    def test_bound_logger_shares_level_filter(self):
        """Test that bound loggers share the same level filter."""
        self.logger.set_level(LogLevel.WARNING)
        child = self.logger.bind(service='test')
        child.info('Filtered out')
        child.warning('Not filtered')
        self.assertEqual(len(self.output), 1)
        self.assertIn('WARNING', self.output[0])

    def test_bound_logger_shares_enabled_state(self):
        """Test that bound loggers have independent enabled state."""
        child = self.logger.bind(service='test')
        child.disable()
        child.info('Child disabled')
        self.logger.info('Parent still enabled')
        self.assertEqual(len(self.output), 1)
        self.assertIn('Parent still enabled', self.output[0])


class TestDefaultLogger(unittest.TestCase):
    """Tests for the default logger instance."""

    def test_default_logger_exists(self):
        """Test that a default logger instance is exported."""
        self.assertIsInstance(logger, IceCreamLogger)

    def test_default_logger_level(self):
        """Test that default logger has DEBUG level."""
        self.assertEqual(logger.level, LogLevel.DEBUG)


if __name__ == '__main__':
    unittest.main()
