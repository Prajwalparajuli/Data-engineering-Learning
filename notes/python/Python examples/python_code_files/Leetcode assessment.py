input = 'python'
temp = []
for char in reversed(input):
    temp.append(char)
output = ''.join(temp)
print(output)

input = 'prroopammiing'
dict = {}
for char in input:
    if char in dict:
        dict[char] = dict[char] + 1
    else:
        dict[char] = 1
output = None
for char in input:
    if dict[char] == 1:
        print(char, dict[char])
        break

input = 'madu'
temp = []
for char in reversed(input):
    temp.append(char)
output = ''.join(temp)
if input == output:
    print(True)
else:
    print(False)


input = "hello"
dict = {}
for char in input:
    if char in dict:
        dict[char] = dict[char] + 1
    else:
        dict[char] = 1
print(dict)

input = 'programming'
temp = []
temp_set = set()
for char in input:
    if char not in temp_set:
        temp_set.add(char)
        temp.append(char)
output = ''.join(temp)
print(output)

input = [1,2,2,3,4,4,6,7,3,6,8,5,1,3,2,4,9,2,1,2,4,2,3,6,6,6,7]
unique = []
seen = set()
for item in input:
	if item not in seen:
		seen.add(item)
		unique.append(item)
print(unique)
print("====")

input = [10,20,5,30,25]
counter = 0
temp = []
for item in range(1, len(input)):
	if input[counter] < input[counter + 1]:
		temp.append(input[counter])
	else:
		counter += 1
print(temp)
