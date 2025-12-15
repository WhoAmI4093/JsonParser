"""
JSON Parser Implementation

This module implements a JSON parser according to RFC 8259 specification.
It provides classes for parsing various JSON elements including strings,
numbers, arrays, objects, and unicode escape sequences.
"""


from typing import Tuple


class UnexpectedEOL(Exception):
    """
    Raised when input byte string ends, but the parser did not expect it to

    :param message: Description of the error
    :type message: str
    """
    pass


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


class InvalidLiteral(Exception):
    """
    Raised when an invalid literal value (not in [true, false, null]) is encountered.

    :param message: Description of the invalid literal error
    :type message: str
    """
    pass


class AbstractThingParser:
    """
    Abstract base class for all JSON parsers.

    :param token_stream: The byte representing an utf-8 encoded string to parse
    :type token_stream: bytes
    :ivar _token_stream: Stored token stream (to prevent modifying by reference should token_stream ever become an instance of a new class)
    :type _token_stream: bytes
    """
    def __init__(self, token_stream: bytes):
        """
        Initializes the parser

        :param token_stream: Bytes representing an utf-8 encoded string representing an object to parse
        :type token_stream: bytes
        """
        self._token_stream = token_stream
        # self.into_python = InternalLibraryError("Internal error").throw

    def parse(self) -> Tuple[object, bytes]:
        """
        Parses the input.

        :returns: Tuple containing the parsed object and remaining bytes
        :rtype: Tuple[object, bytes]
        :raises InternalLibraryError: If called on the abstract base class
        """
        raise InternalLibraryError("Cannot parse an abstract class")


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


# refactor to reduce whitespace overhead in ValueParser
def find_expected_structural_after_ws(expected: bytes, token_stream: bytes) -> bool:
    """
    Tests if a specific structural character follows after leading whitespace

    :param expected: Expected structural character
    :type expected: bytes
    :param token_stream: bytes to test on
    :type token_stream: bytes
    :return: Whether or not the expected structural character is the first one after the leading whitespace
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


class CharParser(AbstractThingParser):
    """
    Parser for individual characters, compliant with `RFC8259 Section 7 <https://datatracker.ietf.org/doc/html/rfc8259#section-7>`_ and `RFC8259 Section 8 <https://datatracker.ietf.org/doc/html/rfc8259#section-8>`_
    """
    def parse(self) -> Tuple[bytes, bytes]:
        """
        Parse a single character from the token stream.

        :returns: Tuple containing the parsed character as a byte and remaining bytes
        :rtype: Tuple[bytes, bytes]
        :raises NotEscaped: If a character requiring escape is not escaped
        :raises InvalidChar: If an invalid escape sequence is encountered
        """
        char, self._token_stream = take(self._token_stream, 1)
        print(f"Found char: {char}")
        # unescaped
        char_ord = ord(char)
        if (0x20 <= char_ord <= 0x21) or (0x23 <= char_ord <= 0x5B) or (0x5D <= char_ord <= 0x10FFFF):
            # self.into_python = make_id_fn(char)
            return char, self._token_stream

        # escape, self._token_stream = take(self._token_stream, 1)
        if char_ord != 0x5C:
            raise NotEscaped(f"Character {char} (ord: {char_ord:x}) needs to be escaped with \"\\\"")

        next_char = peek(self._token_stream, 1)
        if ord(next_char) == 0x0075:
            u, self._token_stream = take(self._token_stream, 1)
            # if ord(u) != 0x0075:
            #    raise InvalidChar("Expected \"u\" to denote an escaped unicode")

            hex_dig = b"0123456789ABCDEF"
            lower_hex_dig = b"abcdef"
            next_four_characters, self._token_stream = take(self._token_stream, 4)

            if not all(map(lambda char: (char in hex_dig) or (char in lower_hex_dig), next_four_characters)):
                raise InvalidChar(f"All characters of {next_four_characters} are required to represent hex digits")

            returning_ord = int(next_four_characters, 16)

            # is a high surrogate?
            if (0xD800 < returning_ord <= 0xD8FF) and len(self._token_stream) >= 6:
                possible_low_surrogate = peek(self._token_stream, 6)

                surrage_escape, possible_low_surrogate = take(possible_low_surrogate, 2)
                if surrage_escape == b"\\u":
                    if not all(map(lambda char: (char in hex_dig) or (char in lower_hex_dig), possible_low_surrogate)):
                        raise InvalidChar(f"All characters of {possible_low_surrogate}"
                                          f" are required to represent hex digits")

                    low_surrogate = int(possible_low_surrogate, 16)
                    # See RFC8259 Section 8.2
                    # if not (0xDC00 <= low_surrogate <= 0xDFFF):
                    # raise InvalidSurrogatePair(f"Expected \\u{possible_low_surrogate} to be a low surrogate in a surrogate pair")

                    code_point = 0x10000 + ((returning_ord - 0xD800) * 2**10) + (low_surrogate - 0xDC00)
                    print(f"Surrogate code point {code_point:x}")
                    result = code_point_to_bytes(code_point)
                    #code_point_bytes = int_to_bytes(code_point)
                    print(f"Surrogate bytes = {result}")

                    # take the surrogate
                    _, self._token_stream = take(self._token_stream, 6)

                    return result, self._token_stream



            print(f"Int ord: {returning_ord}")
            # self.into_python = make_id_fn(chr(returning_ord))
            return code_point_to_bytes(returning_ord), self._token_stream

        escaped_char, self._token_stream = take(self._token_stream, 1)
        # escaped_char_ord = ord(escaped_char)

        translation = {
            b"\x22": b"\x22",
            b"\x5C": b"\x5C",
            b"\x2F": b"\x2F",
            b"\x62": b"\x08",
            b"\x66": b"\x0c",
            b"\x6E": b"\x0A",
            b"\x72": b"\x0D",
            b"\x74": b"\x09"
        }

        if translation.get(escaped_char, None) is not None:
            # self.into_python = make_id_fn(translation[escaped_char])
            return translation[escaped_char], self._token_stream

        raise InvalidChar(f"Expected \"u\" to denote an escaped unicode. Found char {char} ord {char_ord:x}."
                          f" Escaped char is {escaped_char} with ord {ord(escaped_char):x}")


class StringParser(AbstractThingParser):
    """
    Parser for JSON strings, compliant with `RFC8259 Section 7 <https://datatracker.ietf.org/doc/html/rfc8259#section-7>`_
    """
    def parse(self, utf_8=False) -> Tuple[str, bytes]:
        """
        Parse a string from the token stream.

        :returns: Tuple containing the parsed string and remaining bytes
        :rtype: Tuple[str, bytes]
        :raises InvalidChar: If the string doesn't start with the double quotation mark (")
        """
        quotation, self._token_stream = take(self._token_stream, 1)

        if ord(quotation) != 0x22:
            raise InvalidChar("Expected a quotation mark \" \" \"")

        chars = b""
        print(f"Next ord is :: {ord(peek(self._token_stream, 1)):x}")
        while ord(peek(self._token_stream, 1)) != 0x22:
            char, self._token_stream = CharParser(self._token_stream).parse()
            chars += char
            print(f"Next ord is :: {ord(peek(self._token_stream, 1)):x}\nAnd chars are {len(chars)}")
        print(f"Exited! With: {len(chars)}: {chars}")
        quotation, self._token_stream = take(self._token_stream, 1)
        # Never raised considering the while loop above
        # if ord(quotation) != 0x22:
        #    raise InvalidChar("Expected a quotation mark \" \" \"")
        if utf_8:
            print("We r decoding yooo")
            chars = chars.decode("utf8", errors="replace")
            print(f"Decoded to {chars}")
        # self.into_python = make_id_fn(chars)
        return chars, self._token_stream


class UIntParser(AbstractThingParser):
    """
    Parser for unsigned integer numbers.

    :Note: Leading zeros are not allowed per `RFC 8259 section 6 <https://datatracker.ietf.org/doc/html/rfc8259#section-6>`_
    """
    def parse(self) -> Tuple[bytes, bytes]:
        """
        Parse an unsigned integer from the token stream.

        :returns: Tuple containing the integer as bytes and remaining bytes
        :rtype: Tuple[bytes, bytes]
        :raises InvalidChar: If an invalid digit is encountered
        """
        first_dig, self._token_stream = take(self._token_stream, 1)
        ord_first = ord(first_dig)
        if ord_first == 0x30:
            # self.into_python = make_id_fn(0)

            return b"0", self._token_stream

        if not (0x31 <= ord_first <= 0x45):
            raise InvalidChar("Expected a digit 1-9")

        string_representation = first_dig
        while (len(self._token_stream) > 0) and 0x30 <= ord(peek(self._token_stream, 1)) <= 0x39:
            char, self._token_stream = take(self._token_stream, 1)

            string_representation += char

        num = string_representation
        #self.into_python = make_id_fn(num)
        return num, self._token_stream


class NumberDecodeError(Exception):
    """
    Raised when a number cannot be decoded from its supposed string representation.

    :param message: Description of the decoding error
    :type message: str
    """
    pass


# number = [ minus ] int [ frac ] [ exp ]
class NumberParser(AbstractThingParser):
    """
    Parser for numbers. Compliant with `RFC 8259 Section 6 <https://datatracker.ietf.org/doc/html/rfc8259#section-6>`_
    """
    def parse(self) -> Tuple[float | int, bytes]:
        """
        Parse a number from the token stream.

        :returns: Tuple containing the parsed number as float (or int) and remaining bytes
        :rtype: Tuple[float | int, bytes]
        :raises InvalidChar: If an invalid number format is encountered
        :raises NumberDecodeError: If the number cannot be decoded to float
        """
        is_negative = False
        if ord(peek(self._token_stream, 1)) == 0x2D:
            minus, self._token_stream = take(self._token_stream, 1)
            is_negative = True

        # int
        int_part, self._token_stream = UIntParser(self._token_stream).parse()

        # frac
        frac_part_representation = b""
        if (len(self._token_stream) > 0) and ord(peek(self._token_stream, 1)) == 0x2E:
            decimal_point, self._token_stream = take(self._token_stream, 1)

            first_digit, self._token_stream = take(self._token_stream, 1)
            frac_part_representation += first_digit

            if not (0x30 <= ord(first_digit) <= 0x39):
                raise InvalidChar("Expected a digit 0-9 after a decimal point")

            while (len(self._token_stream) > 0) and 0x30 <= ord(peek(self._token_stream, 1)) <= 0x39:
                char, self._token_stream = take(self._token_stream, 1)
                frac_part_representation += char

        else:
            frac_part_representation = b""

        # exp
        exponent = b""
        if (len(self._token_stream)) and ord(peek(self._token_stream)) in [0x65, 0x45]:
            exp_token, self._token_stream = take(self._token_stream, 1)

            # + or -
            if ord(peek(self._token_stream)) in [0x2D, 0x2B]:
                sign, self._token_stream = take(self._token_stream, 1)
                exponent += sign
            else:
                exponent += b"+"
            # rfc does NOT state whether or not leading zeros are allowed in [exp]
            had_non_zero = False
            first_digit, self._token_stream = take(self._token_stream, 1)
            if not (0x30 <= ord(first_digit) <= 0x39):
                raise InvalidChar("Expected a digit 0-9 after the exponent")

            if ord(first_digit) != 0x30:
                exponent += first_digit
                had_non_zero = True

            while 0x30 <= ord(peek(self._token_stream, 1)) <= 0x39:
                char, self._token_stream = take(self._token_stream, 1)
                if had_non_zero or ord(char) != 0x30:
                    exponent += char
                    had_non_zero = True
        else:
            exponent = b"0"
        sign = b"+" if not is_negative else b"-"
        print(int_part is int, sign is int)
        num = sign + int_part

        # num = sign * (middle_part * 10 ** int(exponent))
        print("exp:", exponent, exponent[0])
        try:
            #                                    negative exponent
            if frac_part_representation != b"" or exponent[0] == 45:
                print("HI")
                num += b"." + frac_part_representation + b"e" + exponent
                num = float(num.decode("utf-8"))
            else:
                num += ("0"*int(exponent)).encode("utf8")
                num = int(num.decode("utf-8"))
        except ValueError:
            raise NumberDecodeError(f"Cant decode number from bytes {num}")
        # self.into_python = make_id_fn(num)
        return num, self._token_stream


class ValueParser(AbstractThingParser):
    """
    Parser for JSON values. Compliant with `RFC 8259 Section 3 <https://datatracker.ietf.org/doc/html/rfc8259#section-3>`_
    """
    def parse(self, utf_8=False) -> Tuple[object, bytes]:
        """
        Parse any JSON value from the token stream.

        :returns: Tuple containing the parsed value and remaining bytes
        :rtype: Tuple[object, bytes]
        :raises InvalidChar: If an invalid character is encountered
        :raises InvalidLiteral: If an invalid literal (not in [true, false, null]) is encountered
        """
        # false / null / true
        first_char = peek(self._token_stream)
        ord_first_char = ord(first_char)

        match ord_first_char:
            case 0x66:
                expected_false, self._token_stream = take(self._token_stream, 5)
                if expected_false != b"false":
                    raise InvalidLiteral(f"Invalid literal value: expected false, received {expected_false}")
                # self.into_python = make_id_fn(False)
                return False, self._token_stream
            case 0x6e:
                expected_null, self._token_stream = take(self._token_stream, 4)
                if expected_null != b"null":
                    raise InvalidLiteral(f"Invalid literal value: expected null, received {expected_null}")
                # self.into_python = make_id_fn(None)
                return None, self._token_stream
            case 0x74:
                expected_true, self._token_stream = take(self._token_stream, 4)
                if expected_true != b"true":
                    raise InvalidLiteral(f"Invalid literal value: expected true, received {expected_true}")
                # self.into_python = make_id_fn(True)
                return True, self._token_stream
        print(f"Utf-8 {utf_8}")

        if find_expected_structural_after_ws(b"{", self._token_stream):
            return ObjectParser(self._token_stream).parse(utf_8)

        if find_expected_structural_after_ws(b"[", self._token_stream):
            return ArrayParser(self._token_stream).parse(utf_8)

        if (ord_first_char == 0x2D) or (0x30 <= ord_first_char <= 0x39):
            return NumberParser(self._token_stream).parse()

        if first_char == b"\"":
            print(f"Will we decode ? {utf_8}")
            r = StringParser(self._token_stream).parse(utf_8)
            return r

        raise InvalidChar(f"Unexpected character in value: {first_char} with ord {ord_first_char:x}")


class ArrayParser(AbstractThingParser):
    """
    Parser for JSON arrays. Compliant with `RFC 8259 Section 5 <https://datatracker.ietf.org/doc/html/rfc8259#section-5>`_
    """
    def parse(self, utf_8=False) -> Tuple[list, bytes]:
        """
        Parse a JSON array from the token stream.

        :returns: Tuple containing the parsed list and remaining bytes
        :rtype: Tuple[list, bytes]
        """
        self._token_stream = expect_and_take_structural(b"[", self._token_stream)

        # is empty
        if ord(peek(self._token_stream, 1)) == 0x5D:
            end_array, self._token_stream = take(self._token_stream, 1)
            # self.into_python = make_id_fn([])
            return [], self._token_stream

        parsed_array = []
        while True:
            value, self._token_stream = ValueParser(self._token_stream).parse(utf_8)
            parsed_array.append(value)

            found_end_array, self._token_stream = find_and_take_structural_after_ws_or_ignore(b"]",
                                                                                              self._token_stream)

            if found_end_array:
                # self._token_stream = ExcpectAndTakeStructural(b"]", self._token_stream)
                # self.into_python = make_id_fn(parsed_array)
                return parsed_array, self._token_stream

            self._token_stream = expect_and_take_structural(b",", self._token_stream)


class ObjectParser(AbstractThingParser):
    """
    Parser for JSON objects. Compliant with `RFC 8259 Section 4 <https://datatracker.ietf.org/doc/html/rfc8259#section-4>`_

    Objects are delimited by curly braces and contain key-value pairs.
    Keys are strings, values can be any JSON value.
    """
    def parse(self, utf_8=False) -> Tuple[dict, bytes]:
        """
        Parse a JSON object from the token stream.

        :returns: Tuple containing the parsed dictionary and remaining bytes
        :rtype: Tuple[dict, bytes]
        """
        self._token_stream = expect_and_take_structural(b"{", self._token_stream)
        #
        parsed_obj = {}
        # if empty
        found_end_object, self._token_stream = find_and_take_structural_after_ws_or_ignore(b"}",
                                                                                           self._token_stream)

        if found_end_object:
            # self._token_stream = ExcpectAndTakeStructural(b"}", self._token_stream)
            # self.into_python = make_id_fn(parsed_obj)
            return parsed_obj, self._token_stream
        while True:
            ident, self._token_stream = StringParser(self._token_stream).parse(utf_8)
            self._token_stream = expect_and_take_structural(b":", self._token_stream)

            value, self._token_stream = ValueParser(self._token_stream).parse(utf_8)

            parsed_obj[ident] = value

            found_end_object, self._token_stream = find_and_take_structural_after_ws_or_ignore(b"}",
                                                                                               self._token_stream)

            if found_end_object:
                # self._token_stream = ExcpectAndTakeStructural(b"}", self._token_stream)
                # self.into_python = make_id_fn(parsed_obj)
                return parsed_obj, self._token_stream

            self._token_stream = expect_and_take_structural(b",", self._token_stream)


class InvalidJSON(Exception):
    """
    Raised when the input is not valid JSON.

    :param message: Description of the JSON validation error
    :type message: str
    """
    pass


class JsonParser(AbstractThingParser):
    """
    Top-level JSON parser. Compliant with `RFC 8259 <https://datatracker.ietf.org/doc/html/rfc8259>`_
    """
    def parse(self, utf_8=False) -> object:
        """
        Parse a complete JSON document.

        :returns: The parsed JSON object
        :rtype: object
        :raises InvalidJSON: If the input has extra content
        """
        self._token_stream = take_ws(self._token_stream)

        print(f"Json utf_8: {utf_8}")
        value, self._token_stream = ValueParser(self._token_stream).parse(utf_8)

        self._token_stream = take_ws(self._token_stream)
        if len(self._token_stream) != 0:
            raise InvalidJSON("JSON string must end with optional whitespace")

        return value
