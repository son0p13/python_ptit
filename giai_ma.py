t = int(input())
for _ in range(t):
    res =[]
    s=input().strip()
    for i in range(0,len(s),2):
        ch= s[i]
        count = int(s[i+1])
        res.append(ch * count)
    print ("".join(res))