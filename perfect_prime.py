import math
def isPrime(n):
    if n <=1:
        return False
    else:
        for i in range(2,int(math.sqrt(n))):
            if n%i==0:
                return False
    return True
def reverse(n):
    rev = []
    while n>0:
        r=n%10
        n=n//10
        rev.append(r)
    return int(rev)

t=int(input())
for _ in range(t):
    n=input().strip()
    tmp.append(n)
    for i in range(len(n)):
        

