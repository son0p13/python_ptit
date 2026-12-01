s1 = input().rstrip("\r\n")
s2 = input().rstrip("\r\n")
p = int(input().strip())

pos = max(0, p - 1)
print(s1[:pos] + s2 + s1[pos:])