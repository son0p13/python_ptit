s=input()
if s.startswith("-"):
    s=s[1:]
if len(s)<=1:
    print("0")
else:
    cur = 0
    for i in range(len(s)):
        cur += int(s[i])
    steps=1
    while(cur>=10):
        nxt = 0
        while(cur > 0):
            nxt+= cur % 10
            cur//=10
            steps+=1
    print(steps)