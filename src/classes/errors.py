"""
All the exceptions provided by the parser (Recursion limit reached not included)
"""


class InvalidJSON(Exception):
    """
    Raised when the input is not valid JSON.

    :param message: Description of the JSON validation error
    :type message: str
    """
    pass

class UnexpectedEOL(Exception):
    """
    Raised when input byte string ends, but the parser did not expect it to

    :param message: Description of the error
    :type message: str
    """
    pass

class InternalLibraryError(Exception):
    """
    Raised when an internal error occurs in the parser implementation. Should never occur during intended usage

    :param message: Description of the internal error
    :type message: str
    """
    pass

class NotEscaped(Exception):
    """
    Raised when a character that requires escaping is not escaped.

    :param message: Description of the escaping error
    :type message: str
    """
    pass

class InvalidChar(Exception):
    """
    Raised when an unexpected character is encountered during parsing.

    :param message: Description of the invalid character error
    :type message: str
    """
    pass

class NumberDecodeError(Exception):
    """
    Raised when a number cannot be decoded from its supposed string representation.

    :param message: Description of the decoding error
    :type message: str
    """
    pass


class InvalidLiteral(Exception):
    """
    Raised when an invalid literal value (not in [true, false, null]) is encountered.

    :param message: Description of the invalid literal error
    :type message: str
    """
    pass


class InvalidKey(Exception):
    """
    Raised when a JSON-incompatible key (str, int, etc.) is encountered

    :param message: Description of the invalid key error
    :type message: str
    """
    pass