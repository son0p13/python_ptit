s = input().strip()
if s.startswith("-"):
  s = s[1:]

cur = sum(int(ch) for ch in s)
step = 1
while cur >= 10:
  nxt = 0
  while cur > 0:
    nxt += cur % 10
    cur //= 10
  cur = nxt
  step += 1

print(step)