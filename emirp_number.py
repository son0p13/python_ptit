import math
def isPrime(n):
    if n<2:
        return False
    for i in range(2,int(math.sqrt(n)+1)):
        if n%i == 0:
            return False
    return True
def reverse(n):
    rev = 0
    while n>0:
        rev=rev*10+(n%10)
        n//=10
    return rev
def isEmirp(n):
    if isPrime(n) and isPrime(reverse(n)) and n!=reverse(n):
        return True
    return False
t=int(input())
for _ in range(t):
    a=int(input())
    ans=[]
    for i in range(a):
        for j in range(len(ans)):
            if ans[j]==i:
                continue
            else:
                if isEmirp(i) and (reverse(i)<a):
                    ans.append(i)
                    ans.append(reverse(i))
    print(" ".join(str(x)for x in ans))

    
