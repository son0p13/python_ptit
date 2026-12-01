n = int(input())
matrix = []
for i in range(n):
    row = list(map(int, input().split()))
    matrix.append(row)
threshold = int(input())
tt = 0 
td = 0  
for i in range(n):
    for j in range(n):
        if j > i:
            tt += matrix[i][j]
        elif j < i:
            td += matrix[i][j]

if abs(tt - td) <= threshold:
    print("YES")
    print(abs(tt - td))
else:
    print("NO")
    print(abs(tt - td))