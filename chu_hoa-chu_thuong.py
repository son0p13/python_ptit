s = input()
count1 = 0
count2 = 0
for i in range(len(s)):
    if (s[i].isupper()): 
        count1 += 1
    else:
        count2+= 1
if count1>count2:
    print(s.upper())
else:
    print(s.lower())