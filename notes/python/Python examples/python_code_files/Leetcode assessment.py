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

input = [1,2,3,2,4,5,1]
duplicate = []
seen = set()
for item in input:
	if item not in seen:
		seen.add(item)
	else:
		duplicate.append(item)
print(duplicate)

input = [1,2,3,4,5]
K = 2
for _ in range(K):
     item = input.pop()
     input.insert(0, item)
     
print(input)

input = [10,20,5,30,25]
largest = float('-inf')
second_largest = float('-inf')

for num in input:     
    if num > largest:        
        second_largest = largest    # second_largest = -inf, 10, 20,   
        largest = num               # largest = 10, 20, 30
    elif largest > num and num > second_largest:  
         second_largest = num       # second_largest = -inf, 10, 20, 25
print(second_largest)

input = [1,2,3,2,4,5,1]
duplicate = []
counts = {}
for item in input:
	if item not in counts:
		counts[item] = 1
	else:
		counts[item] += 1

for item in counts:
	if counts[item] > 1:
		duplicate.append(item)
print(duplicate)

input1 = [1,2,3,4]
input2 = [3,4,5,6]
result = list(set(input1) & set(input2))
print(result)

input = [1,2,2,3,3,3]
dict = {}
for item in input:
	if item not in dict:
		dict[item] = 1
	else:
		dict[item] += 1
print(dict)

input = {'A':100,'B':500,'C':300}
print(max(input, key = input.get))

max_key = None
max_value = float('-inf')
for key, value in input.items():
     if value > max_value:
          max_key = key
          max_value = value
print(max_key)

input = {'a': 1, 'b' : 2}
reversed = {}
for key, value in input.items():
	reversed[value] = key
print(reversed)

d1 = {'a' : 1}
d2 = {'b' : 2}

d1.update(d2)
print(d1)

input = "python is good python is easy"

freq = {}
word_list = input.split()

for word in word_list:
    if word not in freq:
        freq[word] = 1
    else:
         freq[word] += 1
print(freq)

d1 = {'a': 1, 'b' : 2}
d2 = {'b': 3, 'c' : 4}

d1.update(d2)
print(d1)

input = 'hello'
reversed = ""
for char in input:
    reversed = char + reversed
print(reversed)

input = 'madam'
reversed = ""
for char in input:
	reversed = char + reversed
if reversed == input:
	print(True)
else:
	print(False)

input = [1,2,4,5]

for i in range(1, len(input) + 2):
	if i not in input:
		print(i)
		break

input = 'hello'
reversed = input[::-1]
print(reversed)

print("●          **")

input = 50

for i in range(1, 11):
	print(f'{input} x {i} = {input*i}')

input = 5

factorial = 1
for i in range(input, 0, -1):
	factorial *= i
print(factorial)

prime_num = []
for i in range(2, 101):
    is_prime = True
    for n in range(2, int(i ** 0.5) + 1):
        if i % n == 0:
            is_prime = False
            break
    if is_prime:
        prime_num.append(i)
print(prime_num)

primes = []

for num in range(2, 101):
    is_prime = True
    for i in range(2, int(num ** 0.5) + 1):
        if num % i == 0:
            is_prime = False
            break
    if is_prime:
        primes.append(num)

print(primes)


spaces = 10
stars = 2

print("●", end="")

for _ in range(spaces):
    print(" ", end="")

for _ in range(stars):
    print("*", end="")

print()

n = 8
first = 0
second = 1

for i in range(n):
    print(first, end = " ")
    next_num = first + second
    first = second
    second = next_num