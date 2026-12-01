s=input()
sum = 0
count = 0
for i in range (len(s)):
    sum+=int(s[i])
    count+=1
    s=sum
print(count)