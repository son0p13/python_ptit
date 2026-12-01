n=int(input())
a=list(map(int,input().split()))
res=[]
for x in a:
    if res and (res[-1]%2==x%2):
        res.pop()
    else:
        res.append(x)
print(len(res))