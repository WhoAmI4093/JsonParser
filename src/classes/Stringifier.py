from .parser import take, peek

def value_stringify(value) -> bytes:
    #print(f"Got type: {type(value)}")
    if isinstance(value, bool) or value is None:
        #print("GOT BOOOOOL")
        if value is True:
            return b"true"
        if value is None:
            return b"null"
        if value is False:
            return b"false"
    if isinstance(value, float) or isinstance(value, int):
        return str(value).encode("utf-8")
    #print("Falling 1")
    if isinstance(value, str):
        return string_stringify(value)
        #print(f"Stringifying: ", value.encode("utf8"))
        # return b"\"" + value.encode("utf8") + b"\""
    #print("Falling 2")
    if isinstance(value, list):
        return array_stringify(value)
    #print("Falling 3")

    #print("Falling 4")
    return object_stringify(value)

def string_stringify(value: str) -> bytes:
    collected = b"\""
    value = value.encode("utf8");
    print(f"Value ", value)
    while len(value) > 0:
        char, value = take(value, 1)
        print(f"Char: ", char)
        char_ord = ord(char)
        if (0x20 <= char_ord <= 0x21) or (0x23 <= char_ord <= 0x5B) or (0x5D <= char_ord <= 0x10FFFF):
            #self.into_python = make_id_fn(char)
            collected += char
        else:
            # just escape it then lol
            collected += b"\\u" + f"{char_ord:x}".zfill(4).encode("utf8")
    return collected + b"\""



def array_stringify(array: list) -> bytes:
    return b"[" + b",".join(list(map(value_stringify, array))) + b"]"
    # return f"[{', '.join(list(map(value_stringify, array)))}]"

def object_stringify(obj: dict) -> bytes:
    s = b"{\n"
    collect = []
    for key, value in obj.items():
        collect.append(b"\n" + value_stringify(key) + b":" + value_stringify(value))
        #collect.append(f"\"{key}\": " + value_stringify(value))
    s += b",\n".join(collect) + b"\n}"
    #s += ",\n".join(collect) + "\n}"
    return s