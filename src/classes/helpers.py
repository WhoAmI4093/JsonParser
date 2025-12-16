"""
Helper functions used
"""


from typing import Tuple
from .errors import *


def take(s: bytes, n: int) -> Tuple[bytes, bytes]:
    """
    Splits bytes object returning the first n bytes and everything afterwards

    :param s: Input bytes
    :type s: bytes
    :param n: Amount of bytes to take
    :type n: int
    :returns: Tuple: (first n bytes, remaining bytes)
    :rtype: Tuple[bytes, bytes]
    :raises UnexpectedEOL: If s contains less than n bytes
    """
    if len(s) < n:
        raise UnexpectedEOL(f"Expected the string to contain at least {n} characters,"
                            f" but string {s} does not have that many")
    # print(f"Took {s[:n]}")
    return s[:n], s[n:]


def peek(s: bytes, n: int = 1) -> bytes:
    """
    "Peeks" the first n bytes of s

    :param s: Input bytes
    :type s: bytes
    :param n: Amount of bytes to peek
    :type n: int
    :returns: First n bytes of s
    :rtype: bytes
    :raises UnexpectedEOL: If s contains less than n bytes
    """
    if len(s) < n:
        raise UnexpectedEOL(f"Expected the string to contain at least {n} characters,"
                            f" but string {s} does not have that many")
    # print(f"peeked {s[:n]}")
    return s[:n]


def find_expected_structural_after_ws(expected: bytes, token_stream: bytes) -> bool:
    """
    Tests if a specific structural character follows after leading whitespace

    :param expected: Expected structural character
    :type expected: bytes
    :param token_stream: bytes to test on
    :type token_stream: bytes
    :return: Whether the expected structural character is the first one after the leading whitespace
    :rtype: bool
    :raises InternalLibraryError: If the expected character is not structural
    """
    if expected not in b"[{]}:,":
        raise InternalLibraryError("Expected character is not structural")
    _token_stream = take_ws(token_stream)
    try:
        expect_and_take_structural(expected, token_stream)
        return True
    except InvalidChar:
        return False


def find_and_take_structural_after_ws_or_ignore(expected: bytes, token_stream: bytes) -> Tuple[bool, bytes]:
    """
    Takes the expected structural character if it follows the leading whitespace, does nothing otherwise

    :param expected: Expected structural character
    :type expected: bytes
    :param token_stream: bytes to test on
    :type token_stream: bytes
    :return: Tuple. First element signifies if the structural character was found; second element represents the remaining bytes
    :rtype: Tuple[bool, bytes]
    :raises InternalLibraryError: If the expected character is not structural
    """
    if (len(expected) != 1) or (expected not in b"[{]}:,"):
        raise InternalLibraryError("Expected character is not structural")
    _token_stream = take_ws(token_stream)
    try:
        _token_stream = expect_and_take_structural(expected, _token_stream)
        return True, _token_stream
    except InvalidChar:
        return False, token_stream


def code_point_to_bytes(code_point: int) -> bytes:
    """
    Translated an interger character codepoint into bytes representing utf-8

    :param code_point: Codepoint to convert
    :type code_point: int
    :return: Bytes representing the relevant character (utf-8 encoded)
    :rtype: bytes
    """
    if code_point <= 0x7F:
        return bytes([code_point])
    elif code_point <= 0x7FF:
        return bytes([
            0xC0 | (code_point >> 6),
            0x80 | (code_point & 0x3F)
        ])
    elif code_point <= 0xFFFF:
        return bytes([
            0xE0 | (code_point >> 12),
            0x80 | ((code_point >> 6) & 0x3F),
            0x80 | (code_point & 0x3F)
        ])
    else:
        # todo! This needs to have an exception if the codepoint is too large
        return bytes([
            0xF0 | (code_point >> 18),
            0x80 | ((code_point >> 12) & 0x3F),
            0x80 | ((code_point >> 6) & 0x3F),
            0x80 | (code_point & 0x3F)
        ])


def take_ws(token_stream: bytes) -> bytes:
    """
    Removes all leading whitespace

    :param token_stream: Bytes to remove whitespace from
    :type token_stream: bytes
    :return: Bytes without leading whitespace
    :rtype: bytes
    """
    if len(token_stream) == 0:
        return token_stream
    _token_stream = token_stream
    # peeked = peek(_token_stream)
    while len(_token_stream) >= 1 and ord(peek(_token_stream)) in [0x20, 0x09, 0x0A, 0x0D]:
        _, _token_stream = take(_token_stream, 1)

    return _token_stream


def expect_and_take_structural(expected: bytes, token_stream: bytes) -> bytes:
    """
    Takes a specific structural character consuming leading whitespace in the process

    :param expected: Expected structural character
    :type expected: bytes
    :param token_stream: Bytes to take the structural character from
    :type token_stream: bytes
    :return: Remaining bytes after taking the structural character
    :rtype: bytes
    :raises InternalLibraryError: If the expected character is not structural
    :raises InvalidChar: If the first character after leading whitespace is not the expected one
    """
    if (len(expected) != 1) or expected not in b"[{]}:,":
        raise InternalLibraryError("Expected character is not structural")
    _token_stream = take_ws(token_stream)
    char, _token_stream = take(_token_stream, 1)
    if char != expected:
        raise InvalidChar(f"Expected {expected}, found {char}")
    _token_stream = take_ws(_token_stream)
    return _token_stream
