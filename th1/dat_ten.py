import itertools
line = input().split()
N = int(line[0])
K = int(line[1])
names = input().split()
unique_names = sorted(list(set(names)))
for comb in itertools.combinations(unique_names, K):
    print(" ".join(comb))