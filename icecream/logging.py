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

"""
Logging module for IceCream with support for different log levels,
color-coded output, and custom attributes for auditing large systems.

Composability Features:
    - bind(): Create child loggers with pre-bound attributes
    - Child loggers inherit parent attributes and can add more
    - Supports currying pattern for reducing boilerplate

Example - Composable Logging:
    # Create a base logger for a service
    service_logger = IceCreamLogger().bind(service="payment-api", version="2.1.0")

    # Create request-specific loggers (inherits service attributes)
    def handle_request(request_id, user_id):
        log = service_logger.bind(request_id=request_id, user_id=user_id)

        log.info("Request started")  # includes service, version, request_id, user_id
        log.debug("Processing payment")
        log.info("Request completed")

    # Create component-specific loggers
    db_logger = service_logger.bind(component="database")
    cache_logger = service_logger.bind(component="cache")

    db_logger.info("Connected")      # service=payment-api, version=2.1.0, component=database
    cache_logger.info("Cache hit")   # service=payment-api, version=2.1.0, component=cache
"""

import enum
import sys
from datetime import datetime
from typing import Any, Callable, Dict, Optional

from .icecream import supportTerminalColorsInWindows


# =============================================================================
# Log Level
# =============================================================================

class LogLevel(enum.Enum):
    """
    Enumeration of available log levels for auditing.

    Each level has an associated numeric value for comparison/filtering.
    Higher values indicate more severe log levels.

    Levels:
        DEBUG (10): Detailed diagnostic information
        INFO (20): General operational information
        WARNING (30): Potential issues that don't prevent operation
        ERROR (40): Errors that affect specific operations
        CRITICAL (50): Severe errors that may crash the application
    """
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50

    def __lt__(self, other: "LogLevel") -> bool:
        if isinstance(other, LogLevel):
            return self.value < other.value
        return NotImplemented

    def __le__(self, other: "LogLevel") -> bool:
        if isinstance(other, LogLevel):
            return self.value <= other.value
        return NotImplemented

    def __gt__(self, other: "LogLevel") -> bool:
        if isinstance(other, LogLevel):
            return self.value > other.value
        return NotImplemented

    def __ge__(self, other: "LogLevel") -> bool:
        if isinstance(other, LogLevel):
            return self.value >= other.value
        return NotImplemented


# =============================================================================
# Colors
# =============================================================================

class Colors:
    """ANSI escape codes for colorized terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    WHITE = '\033[37m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_CYAN = '\033[96m'
    BG_RED = '\033[41m'


# =============================================================================
# Formatting Components
# =============================================================================

class LevelFormatter:
    """
    Handles formatting of log level names and colors.

    This component is responsible for:
    - Mapping log levels to display names
    - Mapping log levels to colors
    - Formatting level text with optional colorization
    """

    # Full level names padded to consistent width for alignment
    LEVEL_NAMES: Dict[LogLevel, str] = {
        LogLevel.DEBUG: 'DEBUG   ',
        LogLevel.INFO: 'INFO    ',
        LogLevel.WARNING: 'WARNING ',
        LogLevel.ERROR: 'ERROR   ',
        LogLevel.CRITICAL: 'CRITICAL',
    }

    # Color mapping for each log level
    LEVEL_COLORS: Dict[LogLevel, str] = {
        LogLevel.DEBUG: Colors.BRIGHT_CYAN,
        LogLevel.INFO: Colors.BRIGHT_GREEN,
        LogLevel.WARNING: Colors.BRIGHT_YELLOW,
        LogLevel.ERROR: Colors.BRIGHT_RED,
        LogLevel.CRITICAL: Colors.BOLD + Colors.BG_RED + Colors.WHITE,
    }

    def get_name(self, level: LogLevel) -> str:
        """Get the display name for a log level."""
        return self.LEVEL_NAMES.get(level, level.name)

    def get_color(self, level: LogLevel) -> str:
        """Get the ANSI color code for a log level."""
        return self.LEVEL_COLORS.get(level, '')

    def format(self, level: LogLevel, colorize: bool = True) -> str:
        """Format a log level with optional colorization."""
        name = self.get_name(level)
        if colorize:
            color = self.get_color(level)
            return f'{color}{name}{Colors.RESET}'
        return name


class TimestampFormatter:
    """
    Handles formatting of timestamps for log output.

    Default format: YYYY-MM-DD HH:MM:SS.mmm
    """

    DEFAULT_FORMAT = '%Y-%m-%d %H:%M:%S.%f'

    def __init__(self, fmt: Optional[str] = None):
        """
        Initialize the timestamp formatter.

        Args:
            fmt: strftime format string (default: YYYY-MM-DD HH:MM:SS.ffffff)
        """
        self.fmt = fmt or self.DEFAULT_FORMAT

    def format(self, dt: Optional[datetime] = None, colorize: bool = True) -> str:
        """
        Format a datetime object for log output.

        Args:
            dt: Datetime to format (default: now)
            colorize: Whether to apply dim color (default: True)

        Returns:
            Formatted timestamp string, truncated to milliseconds
        """
        if dt is None:
            dt = datetime.now()
        # Truncate microseconds to milliseconds
        timestamp = dt.strftime(self.fmt)[:-3]
        if colorize:
            return f'{Colors.DIM}{timestamp}{Colors.RESET}'
        return timestamp


class AttributeFormatter:
    """
    Handles formatting of custom attributes for log output.

    Attributes are formatted as: [key1='value1', key2='value2']
    """

    def format(self, attrs: Dict[str, Any], colorize: bool = True) -> str:
        """
        Format custom attributes for log output.

        Args:
            attrs: Dictionary of attributes to format
            colorize: Whether to apply color (default: True)

        Returns:
            Formatted attributes string, or empty string if no attributes
        """
        if not attrs:
            return ''
        parts = [f'{k}={v!r}' for k, v in attrs.items()]
        formatted = ' [' + ', '.join(parts) + ']'
        if colorize:
            return f'{Colors.BRIGHT_BLUE}{formatted}{Colors.RESET}'
        return formatted


class LogFormatter:
    """
    Combines all formatting components to produce final log output.

    This is the main formatting orchestrator that uses:
    - LevelFormatter for log level formatting
    - TimestampFormatter for timestamp formatting
    - AttributeFormatter for custom attribute formatting
    """

    DEFAULT_FORMAT = '{timestamp} | {level} | {message}{attributes}'

    def __init__(
        self,
        format_string: Optional[str] = None,
        level_formatter: Optional[LevelFormatter] = None,
        timestamp_formatter: Optional[TimestampFormatter] = None,
        attribute_formatter: Optional[AttributeFormatter] = None,
    ):
        """
        Initialize the log formatter.

        Args:
            format_string: Template for log output
            level_formatter: Custom level formatter
            timestamp_formatter: Custom timestamp formatter
            attribute_formatter: Custom attribute formatter
        """
        self.format_string = format_string or self.DEFAULT_FORMAT
        self.level_formatter = level_formatter or LevelFormatter()
        self.timestamp_formatter = timestamp_formatter or TimestampFormatter()
        self.attribute_formatter = attribute_formatter or AttributeFormatter()

    def format(
        self,
        level: LogLevel,
        message: str,
        attrs: Dict[str, Any],
        include_timestamp: bool = True,
        colorize: bool = True,
    ) -> str:
        """
        Format a complete log message.

        Args:
            level: The log level
            message: The log message
            attrs: Custom attributes
            include_timestamp: Whether to include timestamp
            colorize: Whether to colorize output

        Returns:
            Fully formatted log string
        """
        timestamp = ''
        if include_timestamp:
            timestamp = self.timestamp_formatter.format(colorize=colorize)

        level_str = self.level_formatter.format(level, colorize=colorize)
        attributes = self.attribute_formatter.format(attrs, colorize=colorize)

        return self.format_string.format(
            timestamp=timestamp,
            level=level_str,
            message=message,
            attributes=attributes,
        )


# =============================================================================
# Attribute Binding
# =============================================================================

class BoundAttributes:
    """
    Manages bound (pre-configured) attributes for a logger.

    This component handles:
    - Storing bound attributes
    - Merging bound attributes with call-time attributes
    - Creating new instances with additional attributes
    """

    def __init__(self, attrs: Optional[Dict[str, Any]] = None):
        """
        Initialize with optional pre-bound attributes.

        Args:
            attrs: Initial attributes to bind
        """
        self._attrs: Dict[str, Any] = attrs.copy() if attrs else {}

    @property
    def attrs(self) -> Dict[str, Any]:
        """Get a copy of the bound attributes."""
        return self._attrs.copy()

    def merge(self, call_attrs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge bound attributes with call-time attributes.

        Call-time attributes take precedence over bound attributes.

        Args:
            call_attrs: Attributes passed at call time

        Returns:
            Merged dictionary of all attributes
        """
        return {**self._attrs, **call_attrs}

    def bind(self, **new_attrs: Any) -> "BoundAttributes":
        """
        Create a new BoundAttributes with additional attributes.

        Args:
            **new_attrs: New attributes to add

        Returns:
            New BoundAttributes instance with merged attributes
        """
        merged = {**self._attrs, **new_attrs}
        return BoundAttributes(merged)


# =============================================================================
# Output Handler
# =============================================================================

class OutputHandler:
    """
    Handles writing log output to the destination.

    This component is responsible for:
    - Writing formatted log messages to output
    - Handling platform-specific concerns (Windows colors)
    """

    def __init__(self, output_function: Optional[Callable[[str], None]] = None):
        """
        Initialize the output handler.

        Args:
            output_function: Custom function for writing output
        """
        self._output_function = output_function

    def write(self, message: str) -> None:
        """
        Write a message to the output destination.

        Args:
            message: The formatted message to write
        """
        if self._output_function:
            self._output_function(message)
        else:
            self._default_output(message)

    def _default_output(self, message: str) -> None:
        """Default output function that prints to stderr."""
        with supportTerminalColorsInWindows():
            print(message, file=sys.stderr)


# =============================================================================
# Level Filter
# =============================================================================

class LevelFilter:
    """
    Filters log messages based on minimum log level.

    This component determines whether a message at a given level
    should be output based on the configured minimum level.
    """

    def __init__(self, min_level: LogLevel = LogLevel.DEBUG):
        """
        Initialize the level filter.

        Args:
            min_level: Minimum level to allow through (default: DEBUG)
        """
        self.min_level = min_level

    def should_log(self, level: LogLevel) -> bool:
        """
        Check if a message at the given level should be logged.

        Args:
            level: The level of the message

        Returns:
            True if the message should be logged, False otherwise
        """
        return level >= self.min_level


# =============================================================================
# Main Logger Class
# =============================================================================

class IceCreamLogger:
    """
    A composable logger for auditing large systems with color-coded output.

    This logger composes several components:
    - LogFormatter: Formats log messages
    - BoundAttributes: Manages pre-bound context attributes
    - OutputHandler: Writes output to destination
    - LevelFilter: Filters messages by level

    Features:
    - Multiple log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    - Color-coded output for easy visual distinction
    - Timestamp on every log entry
    - Support for custom attributes
    - Composable via bind() for currying attributes
    - Configurable minimum log level and output function

    Basic Usage:
        from icecream import IceCreamLogger, LogLevel

        logger = IceCreamLogger()
        logger.info("Application started")
        logger.error("Failed to connect", host="localhost", port=5432)

    Composability with bind():
        The bind() method creates a new logger with pre-bound attributes.
        This enables a currying pattern where you progressively add context.

        # Service-level logger (bound once at startup)
        app_logger = IceCreamLogger().bind(
            service="user-api",
            environment="production",
            host="server-01"
        )

        # Request-level logger (bound per request)
        def handle_request(req):
            request_log = app_logger.bind(
                request_id=req.id,
                user_id=req.user_id,
            )
            # Now just pass the message - all context is pre-bound!
            request_log.info("Request received")
            request_log.info("Request completed")

        # Chain binds for deeply nested context
        users_log = base.bind(layer="api").bind(version="v2").bind(resource="users")
    """

    def __init__(
        self,
        level: LogLevel = LogLevel.DEBUG,
        output_function: Optional[Callable[[str], None]] = None,
        include_timestamp: bool = True,
        format_string: Optional[str] = None,
        colorize: bool = True,
        _formatter: Optional[LogFormatter] = None,
        _bound_attrs: Optional[BoundAttributes] = None,
        _output_handler: Optional[OutputHandler] = None,
        _level_filter: Optional[LevelFilter] = None,
    ):
        """
        Initialize the logger.

        Args:
            level: Minimum log level to output (default: DEBUG)
            output_function: Custom output function (default: stderr print)
            include_timestamp: Whether to include timestamps (default: True)
            format_string: Custom format string (default: standard format)
            colorize: Whether to colorize output (default: True)
        """
        self.include_timestamp = include_timestamp
        self.colorize = colorize
        self._enabled = True

        # Initialize components
        self._formatter = _formatter or LogFormatter(format_string=format_string)
        self._bound_attrs = _bound_attrs or BoundAttributes()
        self._output_handler = _output_handler or OutputHandler(output_function)
        self._level_filter = _level_filter or LevelFilter(level)

    @property
    def level(self) -> LogLevel:
        """Get the current minimum log level."""
        return self._level_filter.min_level

    def set_level(self, level: LogLevel) -> None:
        """Set the minimum log level."""
        self._level_filter.min_level = level

    def enable(self) -> None:
        """Enable logging output."""
        self._enabled = True

    def disable(self) -> None:
        """Disable logging output."""
        self._enabled = False

    def bind(self, **attrs: Any) -> "IceCreamLogger":
        """
        Create a child logger with additional bound attributes.

        Bound attributes are automatically included in every log call,
        reducing boilerplate when logging in a specific context.

        Args:
            **attrs: Attributes to bind to the new logger

        Returns:
            A new IceCreamLogger with the bound attributes

        Examples:
            # Bind service-level context once
            service_log = logger.bind(service="auth", version="1.0")

            # All subsequent logs include service and version
            service_log.info("Starting up")
            service_log.error("Connection failed", retry_count=3)

            # Create more specific child loggers
            db_log = service_log.bind(component="postgres")
            db_log.info("Query executed", duration_ms=42)

            # Chain multiple binds for deeply nested context
            request_log = service_log.bind(request_id="abc").bind(user="admin")
        """
        new_bound_attrs = self._bound_attrs.bind(**attrs)

        return IceCreamLogger(
            include_timestamp=self.include_timestamp,
            colorize=self.colorize,
            _formatter=self._formatter,
            _bound_attrs=new_bound_attrs,
            _output_handler=self._output_handler,
            _level_filter=self._level_filter,
        )

    def _log(self, level: LogLevel, message: str, **attrs: Any) -> None:
        """Internal logging method."""
        if not self._enabled:
            return

        if not self._level_filter.should_log(level):
            return

        merged_attrs = self._bound_attrs.merge(attrs)
        formatted = self._formatter.format(
            level=level,
            message=message,
            attrs=merged_attrs,
            include_timestamp=self.include_timestamp,
            colorize=self.colorize,
        )
        self._output_handler.write(formatted)

    def debug(self, message: str, **attrs: Any) -> None:
        """Log a debug message."""
        self._log(LogLevel.DEBUG, message, **attrs)

    def info(self, message: str, **attrs: Any) -> None:
        """Log an info message."""
        self._log(LogLevel.INFO, message, **attrs)

    def warning(self, message: str, **attrs: Any) -> None:
        """Log a warning message."""
        self._log(LogLevel.WARNING, message, **attrs)

    def error(self, message: str, **attrs: Any) -> None:
        """Log an error message."""
        self._log(LogLevel.ERROR, message, **attrs)

    def critical(self, message: str, **attrs: Any) -> None:
        """Log a critical message."""
        self._log(LogLevel.CRITICAL, message, **attrs)

    def log(self, level: LogLevel, message: str, **attrs: Any) -> None:
        """Log a message at the specified level."""
        self._log(level, message, **attrs)


# Default logger instance
logger = IceCreamLogger()
