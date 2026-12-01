t=int(input())
for _ in range(t):
    n = int(input())
    count = 1
    while(n>=10):
        tmp = n % 10
        n=n//10
        if (n%10 > tmp):
            count = 0
            break
    if (count== 0):
        print("NO")
    else:
        print("YES")