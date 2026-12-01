P = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_."
pos = {ch: idx for idx, ch in enumerate(P)}
while True:
    line = input().strip()
    if not line:
        continue
    