n = int(input())
number= []
for i in range(n):
    s = input()
    tmp=""
    for char in s:
        if("0"<= char <="9"):
            tmp += char
        else: 
            if tmp != "":
                number.append(int(tmp))
                tmp=""
    if tmp !="":
        number.append(int(tmp))
    number.sort()
for num in number:
    print(num)