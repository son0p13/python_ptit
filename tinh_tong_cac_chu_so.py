t=int(input())
for _ in range(t):
    s=input().strip()
    res=[]
    sum = 0
    for i in range(len(s)):
        if 'A'<=s[i]<='Z':
            res.append(s[i])
        if '0'<=s[i]<='9':
            sum+=int(s[i])
    res.sort()
    print("".join(res)+str(sum))