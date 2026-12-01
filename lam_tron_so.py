t = int(input())
for i in range(t):
    n = int(input())
    base = 10
    while n > base:
        rem = n % base
        if rem >= base // 2:
            n = n - rem + base
        else:
            n = n - rem
        base *= 10
    print(n)