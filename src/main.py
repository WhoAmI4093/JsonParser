from src.classes.parser import StringParser, JsonParser

s = open("../test/teststring", encoding="utf-8").read()
print(s)
parsed, _ = StringParser(s).parse()
#print(parsed)
j = open("../test/nested.json", encoding="utf-8").read()
#print(j)
parsed = JsonParser(j).parse()
print(parsed)
#assert parsed == "strings𒁤tringWow÷𝄞\\\""

