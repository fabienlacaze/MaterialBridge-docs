import json, os, time, uuid

SAVED = r"C:/Path/To/YourProject/Saved/MaterialBridge"   # change this to your project

def send(command, timeout=60, **args):
    """Write a request, wait for the plugin's answer, return its data."""
    request, answer = (os.path.join(SAVED, "material_%s.json" % n) for n in ("request", "response"))
    rid = uuid.uuid4().hex
    with open(request + ".tmp", "w", encoding="utf-8") as f:
        json.dump({"id": rid, "command": command, "args": args}, f)
    os.replace(request + ".tmp", request)
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(0.2)
        try:
            with open(answer, encoding="utf-8-sig") as f:
                r = json.load(f)
        except (OSError, ValueError):
            continue
        if r.get("id") == rid:
            if r.get("status") != "ok":
                raise RuntimeError(r.get("message"))
            return r.get("data")
    raise TimeoutError("No answer: is the editor open with the plugin enabled?")


if __name__ == "__main__":
    M = "/Game/Materials/M_Red"
    send("create", path=M, nodes=[])
    color = send("add_expression", path=M, type_name="Constant3Vector", properties={"Constant": "(R=1,G=0,B=0,A=1)"})["name"]
    send("set_output", path=M, output="BaseColor", expression=color)
    send("compile_material", path=M, wait=True)
    send("save_material", path=M)
