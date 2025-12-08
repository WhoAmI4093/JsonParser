import itertools
import unittest
import json
import pytest
import msgspec
from src.classes.parser import StringParser, JsonParser, NotEscaped, InvalidChar, InvalidLiteral, UnexpectedEOL, \
    InvalidJSON, NumberDecodeError
from src.classes.Stringifier import object_stringify, value_stringify
import sys
#sys.setrecursionlimit()


class JsonParserTests(unittest.TestCase):
    def test_string_parse_ok(self):
        s = open("./test/teststring", mode="rb").read()
        parsed, _ = StringParser(s).parse()
        assert parsed == b"strings\xF0\x92\x81\xA4tringWow\xC3\xB7\xF0\x9D\x84\x9E\""
        parsed, _ = StringParser(s).parse(True)
        assert parsed == "strings𒁤tringWow÷𝄞\""

    def test_string_without_end(self):
        s = b"\"start"
        with pytest.raises(UnexpectedEOL):
            parsed, _ = StringParser(s).parse()

    def test_assert_eq(self):
        j = open("./test/nested.json", mode="rb").read()
        d=msgspec.json.Decoder()
        #one = JsonParser(j).parse()
        print("own done")
        #two = json.loads(j)
        print("native done")
        #assert one == two
        assert JsonParser(j).parse(True) == json.loads(j)
        #assert JsonParser(j).parse() == d.decode(j)

from os import listdir
from os.path import isfile, join
parsing_files = [f for f in listdir("test/test_parsing") if isfile(join("test/test_parsing", f))]
transform_files = [f for f in listdir("test/test_transform") if isfile(join("test/test_transform", f))]
errors = ( NotEscaped, InvalidChar, InvalidLiteral, UnexpectedEOL, InvalidJSON, NumberDecodeError )


@pytest.mark.parametrize("file", parsing_files)
def test_parsing(file):
    contents = open(f"test/test_parsing/{file}", mode="rb").read()
    if file[0] == "y":
        JsonParser(contents).parse(True)
    if file[0] == "i":
        try:
            JsonParser(contents).parse(True)
        except Exception as e:
            with pytest.raises(errors):
                raise
        pass
    if file[0] == "n":
        with pytest.raises(errors):
            JsonParser(contents).parse(True)

@pytest.mark.parametrize("file", parsing_files)
def test_results(file):
    contents = open(f"test/test_parsing/{file}", mode="rb").read()
    if file[0] == "y":
        assert JsonParser(contents).parse(True) == json.loads(contents)

@pytest.mark.parametrize("file", parsing_files)
def test_back_and_fourth(file):
    contents = open(f"test/test_parsing/{file}", mode="rb").read()
    if file[0] == "y":
        parsed = JsonParser(contents).parse(True)
        print(f"Parsed:\n", parsed)
        stringified = value_stringify(parsed)
        print(f"Stringified:\n", stringified)
        assert isinstance(stringified, str)
        stringified = stringified.encode("utf8")
        assert parsed == JsonParser(stringified).parse(True)

@pytest.mark.parametrize("transform_file", transform_files)
def test_transform(transform_file):
    contents = open(f"test/test_transform/{transform_file}", mode="rb").read()
    JsonParser(contents).parse()


if __name__ == "__main__":
   JsonParserTests().test_assert_eq()
   test_parsing()