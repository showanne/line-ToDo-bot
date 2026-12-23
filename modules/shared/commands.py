COMMON_COMMANDS = {
    "help": ("help", "幫助", "說明", "指令"),
    "list": ("list", "清單", "列表"),
    "add": ("新增",),
    "cancel": ("取消",),
}


def matches_command(text: str, command: str, aliases=()) -> bool:
    candidates = COMMON_COMMANDS.get(command, ()) + tuple(aliases)
    normalized = " ".join((text or "").strip().split()).casefold()
    return normalized in {candidate.casefold() for candidate in candidates}
