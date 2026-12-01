import math


def is_prime(n):
  if n <= 1:
    return False
  for i in range(2, math.isqrt(n) + 1):
    if n % i == 0:
      return False
  return True


def reverse_num(n):
  rev = 0
  while n > 0:
    rev = rev * 10 + (n % 10)
    n //= 10
  return rev


def digit_sum(n):
  total = 0
  while n > 0:
    total += n % 10
    n //= 10
  return total


t = int(input().strip())
for _ in range(t):
  x = int(input().strip())
  if is_prime(x) and is_prime(reverse_num(x)) and is_prime(digit_sum(x)):
    print("YES")
  else:
    print("NO")