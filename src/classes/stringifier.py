"""
"Stringifies" JSON into its byte representation
"""


from .parser import take
from .errors import InvalidKey

def value_stringify(value) -> bytes:
    """
    Converts a python value into its JSON related form. Intended to be used with dictionaries

    :param value: Value to convert
    :type value: any
    :return: Bytes of JSON that resembles value
    :rtype: bytes
    """

    if isinstance(value, bool) or value is None:
        if value is True:
            return b"true"
        if value is None:
            return b"null"
        if value is False:
            return b"false"
    if isinstance(value, float) or isinstance(value, int):
        return str(value).encode("utf-8")
    if isinstance(value, str):
        return string_stringify(value)
    if isinstance(value, list):
        return array_stringify(value)
    return object_stringify(value)


def string_stringify(value: str) -> bytes:
    """
    "Stringifies" a string into its byte representation compatible with the JSON parser
    :param value: String to "stringify"
    :type value: str
    :return: Byte representation of the string, compatible with the JSON parser
    :rtype: bytes
    """

    collected = b"\""
    value = value.encode("utf8")
    while len(value) > 0:
        char, value = take(value, 1)
        print(f"Char: ", char)
        char_ord = ord(char)
        if (0x20 <= char_ord <= 0x21) or (0x23 <= char_ord <= 0x5B) or (0x5D <= char_ord <= 0x10FFFF):
            collected += char
        else:
            collected += b"\\u" + f"{char_ord:x}".zfill(4).encode("utf8")
    return collected + b"\""


def array_stringify(array: list) -> bytes:
    """
    Converts a list into bytes compatible with the JSON parser

    :param array: Array to stringify
    :type array: list
    :return: Bytes representing the resulting json
    :rtype: bytes
    """

    return b"[" + b",".join(list(map(value_stringify, array))) + b"]"


def object_stringify(obj: dict) -> bytes:
    """
    Converts a dictionary into bytes compatible with the JSON parser

    :param obj: Dictionary to stringify
    :type obj: dict
    :return: Bytes representing said object compatible with the JSON parser
    :rtype: bytes
    """

    s = b"{\n"
    collect = []
    for key, value in obj.items():
        if not isinstance(key, str):
            raise InvalidKey(f"Expected key {key} to be of type str")

        collect.append(b"\n" + value_stringify(key) + b":" + value_stringify(value))
    s += b",\n".join(collect) + b"\n}"

    return s
