import math
def isPrime(n):
    if n <=1:
        return False
    else:
        for i in range(2,int(math.sqrt(n)+1)):
            if n%i==0:
                return False
    return True
def reverse(n):
    rev = []
    while n>0:
        r=n%10
        n=n//10
        rev.append(r)
    return int(''.join(map(str, rev)))
def sum(n):
    s=0
    while n>0:
        r=n%10
        n=n//10
        s+=r
    return s
t=int(input())
for _ in range(t):
    n=input().strip()
    if isPrime(int(n)) and isPrime(reverse(int(n))) and isPrime(sum(int(n))):
        print("YES")
    else:
        print("NO")

