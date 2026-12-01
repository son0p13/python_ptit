line1 = input().split()
n = int(line1[0])
m = int(line1[1])
line2 = input().split()
set_a = set()
for i in range(n):
    set_a.add(int(line2[i]))
    
line3 = input().split()
set_b = set()
for i in range(m):
    set_b.add(int(line3[i]))
    
intersection = sorted(list(set_a.intersection(set_b)))
diff_a_b = sorted(list(set_a.difference(set_b)))
diff_b_a = sorted(list(set_b.difference(set_a)))
print(*(intersection))
print(*(diff_a_b))
print(*(diff_b_a))