t= int(input())
for _ in range(t):
    n = input()
    so1=n[0]+n[1]
    so2=n[len(n)-2]+n[len(n)-1]
    if so1==so2:
        print("YES")
    else: print("NO")