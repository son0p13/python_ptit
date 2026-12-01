t=int(input())
for _ in range(t):
    n=input()
    count = 0
    for i in range (len(n)):
        if n[i] != "4" and n[i]!="7":
            count = 0
            break
        else:
            count = 1
    if count == 1:
        print("YES")
    else:
        print("NO")