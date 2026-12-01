s = input().strip()
if s.startswith("-"):
  s = s[1:]

if len(s) <= 1:
  print(0)
else:
  cur = 0
  for i in range(len(s)):
    cur += int(s[i])
  step = 1

  while cur >= 10:
    nxt = 0
    while cur > 0:
      nxt += cur % 10
      cur //= 10
    cur = nxt
    step += 1

  print(step)