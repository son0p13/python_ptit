import sys

a, k, n = map(int, input().split())

first = (a // k + 1) * k
start_b = first - a

if start_b > n - a:
    sys.stdout.write("-1\n")
else:
    res = " ".join(str(b) for b in range(start_b, n - a + 1, k))
    sys.stdout.write(res + "\n")