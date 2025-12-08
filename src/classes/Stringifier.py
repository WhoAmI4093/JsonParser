def value_stringify(value) -> str:
    print(f"Got type: {type(value)}")
    if isinstance(value, bool) or value is None:
        print("GOT BOOOOOL")
        if value is True:
            return "true"
        if value is None:
            return "null"
        if value is False:
            return "false"
    if isinstance(value, float) or isinstance(value, int):
        return str(value)
    print("Falling 1")
    if isinstance(value, str):
        return f"\"{value}\""
    print("Falling 2")
    if isinstance(value, list):
        return array_stringify(value)
    print("Falling 3")

    print("Falling 4")
    return object_stringify(value)

def array_stringify(array: list) -> str:
    return f"[{', '.join(list(map(value_stringify, array)))}]"

def object_stringify(obj: dict) -> str:
    s = "{\n"
    collect = []
    for key, value in obj.items():
        collect.append(f"\"{key}\": " + value_stringify(value))
    s += ",\n".join(collect) + "\n}"
    return s