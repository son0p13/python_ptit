t=int(input())
for _ in range(t):
    n=int(input().strip())
    for i in range(1, len(n)):
        tmp=0
        if(n[i].isdigit()and n[i+1].isdigit()):
            if(int(n[i]+n[i+1])>tmp):
                tmp=int(n[i]+n[i+1])
    print(tmp)
