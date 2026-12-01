T = int(input())
for _ in range(T):
    N = int(input())
    s = 0.0
    if N % 2 != 0:
        for i in range(1, N + 1, 2):
            s += 1 / i
    else:
        for i in range(2, N + 1, 2):
            s += 1 / i
    print(f"{s:.6f}")