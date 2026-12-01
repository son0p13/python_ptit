f=[0]*93
f[1]=1
f[2]=1
arr=[]
for i in range(2,93):
    f[i]=f[i-1]+f[i-2]
t=int(input())
for _ in range(t):
    a,b=map(int,input().split())
    for i in range(a,b+1):
        arr.append(f[i])
    print(" ".join(map(str, arr)))