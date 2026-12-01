t = int(input())

for _ in range(t):
  s1 = input().strip()
  n = len(s1)
  ok = True

  for i in range(1, n):
    tmp1 = abs(ord(s1[i]) - ord(s1[i - 1]))
    tmp2 = abs(ord(s1[n - 1 - i]) - ord(s1[n - i]))
    if tmp1 != tmp2:
      ok = False
      break

  print("YES" if ok else "NO")