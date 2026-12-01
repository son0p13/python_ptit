def check(s):
    if len(s) % 2 != 0:
        return False
    if s != s[::-1]:
        return False
    for ch in s:
        if ch not in ("0", "2", "4", "6", "8"):
            return False
    return True


t = int(input().strip())
for _ in range(t):
    n = int(input().strip())
    res = []
    for x in range(2, n):
        if check(str(x)):
            res.append(str(x))
    print(" ".join(res))