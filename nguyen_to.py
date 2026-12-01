import math

T = int(input())
for _ in range(T):
    N = int(input())   
    k = 0
    for i in range(1, N):
        if math.gcd(i, N) == 1:
            k += 1
    is_prime = True
    if k < 2:
        is_prime = False
    else:
        for i in range(2, int(math.isqrt(k)) + 1):
            if k % i == 0:
                is_prime = False
                break               
    if is_prime:
        print("YES")
    else:
        print("NO")