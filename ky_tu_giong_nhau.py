T = int(input())

for _ in range(T):
    N = int(input())
    costs = input().split()
    X = int(costs[0])
    Y = int(costs[1])
    Z = int(costs[2])

    dp = [float('inf')] * (N + 1)
    if N >= 1:
        dp[1] = X
    for i in range(2, N + 1):
        if i % 2 == 0:
            dp[i] = min(dp[i], dp[i // 2] + Z)
            dp[i] = min(dp[i], dp[(i // 2) + 1] + Z + Y)
        else:
            dp[i] = min(dp[i], dp[(i - 1) // 2] + Z + X)
            dp[i] = min(dp[i], dp[(i + 1) // 2] + Z + Y)
            
        dp[i] = min(dp[i], dp[i - 1] + X)
        
    print(dp[N])