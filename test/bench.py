import json
import timeit

from src.classes.parser import JsonParser
f = open("../test/test_parsing/i_object_key_lone_2nd_surrogate.json", mode="rb").read()

JsonParser(f).parse()
tests_amount = 100
nsec = 1/10**9
file = "nested.json"

def nice_time(name: str, time: float):
    print(f"{name}: {time/tests_amount/nsec:15f}nsec")

json_nested = timeit.timeit(stmt="json.loads(j)", setup=f"import json; j = open('./{file}').read()", number=tests_amount)
own_nested = timeit.timeit(stmt="JsonParser(j).parse()", setup=f"from src.classes.parser import JsonParser; j = open('./{file}').read()", number=tests_amount)
msgspec_nested = timeit.timeit(stmt="msgspec.json.decode(j)", setup=f"import msgspec; j = open('./{file}').read()", number=tests_amount)
#optimised_native = timeit.timeit(stmt="msgspec.json.decode(j)", setup=f"import msgspec; j = open('./{file}').read();", number=tests_amount)

nice_time("Own", own_nested)
nice_time("Json-native", json_nested)
nice_time("msgspec", msgspec_nested)

print(f"Ratio to native: {own_nested/json_nested}")