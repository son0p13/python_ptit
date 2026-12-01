
import math
def isPrime(n):
    if n < 2:
        return False
    for i in range(2,int(math.sqrt(n))+1):
        if n % i == 0:
            return False
    return True
def tong_chu_so(n):
    s=0
    while n>0:
        s+=n%10
        n//=10
    return s
t=int(input())
for _ in range(t):
    a,b=map(int,input().split())
    ucnl=math.gcd(a,b)
    if (isPrime(tong_chu_so(ucnl))):
        print("YES")
    else: 
        print("NO")