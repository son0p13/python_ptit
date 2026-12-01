n = int(input())
students = []
student_dict = {}

for _ in range(n):
    msv = input().strip()
    name = input().strip()
    sclass = input().strip()
    
    info = {
        'msv': msv,
        'name': name,
        'class': sclass,
        'score': 10,  
        'note': ''
    }
    students.append(info)
    student_dict[msv] = info
for _ in range(n):
    line = input().split()
    msv = line[0]
    attendance = line[1]  
    absent_count = attendance.count('v')  # Số buổi vắng
    late_count = attendance.count('m')    # Số buổi đến muộn
    score = 10 - (absent_count * 2 + late_count * 1)   
    if score < 0:
        score = 0  
    if msv in student_dict:
        student_dict[msv]['score'] = score
        if score == 0:
            student_dict[msv]['note'] = 'KDDK'
for student in students:
    if student['note']:
        print(f"{student['msv']} {student['name']} {student['class']} {student['score']} {student['note']}")
    else:
        print(f"{student['msv']} {student['name']} {student['class']} {student['score']}")