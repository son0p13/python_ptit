import sys
for line in sys.stdin:
    n = int(line.strip())
    if n == 0:
        break
    if n == 1:
        print (1)
        continue
    count = 1
    temp = n
    while temp !=1:
        if temp % 2 == 0:
            temp = temp // 2
        else:
            temp = 3 * temp + 1
        count += 1
    print (count)