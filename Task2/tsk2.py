
arr = [1,2,2]
min_candy = 3

if arr[0] > arr[1] or (arr[0] < arr[1] and arr[1] >= arr[2]):
    min_candy +=1

if arr[2] > arr[1]:
    min_candy +=1

print(min_candy)