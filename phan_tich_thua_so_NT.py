t = int(input())

for _ in range(t):
  n = int(input())
  parts = ["1"]

  i = 2
  while i * i <=n:
        if n% i == 0:
            count =0
            while n%i == 0:
                n //= i
                count +=1
                parts.append(f"{i} ^ {count}")
                i+=1
        if n>1:
            parts.append(f"{n}^1")
        print(" * ".join(parts))