t = int(input())

for _ in range(t):
  s = input().strip()
  if not s : 
    print()
    continue


  res = []
  cnt =1
  for i in range(len(s)-1):
    if(s[i]==s[i+1]):
      cnt+=1
    else:
      res.append(f"{cnt}{s[i]}")
      cnt = 1
  res.append(f"{cnt}{s[-1]}")
  print("".join(res))

