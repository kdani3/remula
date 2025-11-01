def str_to_seconds(string):
    m, s = string.split(":")
    return  int(m) * 60 + int(s)


def time_to_seconds(ts):
    if isinstance(ts, (int)):
        return ts
    parts = [int(p) for p in ts.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes * 60 + seconds)