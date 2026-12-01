import math


def is_prime(x):
  if x <= 1:
    return False
  for i in range(2, math.isqrt(x) + 1):
    if x % i == 0:
      return False
  return True


def is_perfect_prime(n):
  if not is_prime(n):
    return False

  temp = n
  rev = 0
  digit_sum = 0

  while temp > 0:
    d = temp % 10
    if d not in (2, 3, 5, 7):
      return False
    digit_sum += d
    rev = rev * 10 + d
    temp //= 10

  return is_prime(digit_sum) and is_prime(rev)


t = int(input().strip())
for _ in range(t):
  n = int(input().strip())
  print("Yes" if is_perfect_prime(n) else "No")