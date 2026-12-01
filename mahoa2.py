k=int(input()).strip()
s=input().strip()
res =[]
for i in range(len(s)):
    ch = s[i]
    res.append((ch+k)%28)
print(res)