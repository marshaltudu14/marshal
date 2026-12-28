"""The file as it will be after an Edit or a Write."""

def written(tool: str, call: dict, before: str) -> str:
    if tool == "Write":
        return str(call.get("content") or "")
    return before.replace(str(call.get("old_string") or "").replace("\r\n", "\n"),
                          str(call.get("new_string") or "").replace("\r\n", "\n"),
                          -1 if call.get("replace_all") else 1)
