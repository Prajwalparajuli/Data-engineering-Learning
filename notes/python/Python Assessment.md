## Section A - Strings

### Q1
Write a program to reverse a string without using slicing.
Example: Input: “python” Output: “nohtyp”

```python
input = 'python'
temp = []
for char in reversed(input):
	temp.append(char)
output = ''.join(temp)
print(output)
```
### Q2
Find the first non-repeating character in a string.
Example: Input: “programming” Output: “p”

```python
input = 'programming'
dict = {}
for char in input:
	if char in dict:
		dict[char] = dict[char] + 1
	else:
		dict[char] = 1

for char in input:
	if dict[char] == 1:
		print(char)
		break
```

### Q3
Check if a string is a palindrome.
Example: Input: “madam” Output: True

```python
input = 'madam'
temp = []

for char in reversed(input):
    temp.append(char)

output = ''.join(temp)

if input == output:
    print(True)
else:
    print(False)
```

### Q4
Count the frequency of each character in a string.
Example: Input: “hello” Output: h:1 e:1 l:2 o:1

```python
input = 'hello'
dict = {}
for char in input:
	if char in dict:
		dict[char] = dict[char] + 1
	else:
		dict[char] = 1
print(dict)
```

### Q5
Remove duplicate characters from a string while preserving order.
Example: Input: “programming” Output: “progamin”

```python
input = 'programming'
unique = []
seen = set()
for char in input:
	if char not in seen:
		seen.add(char)
		unique.append(char)
output = ''.join(unique)
print(output)
```

---

## Section B - Lists

### Q6
Remove duplicates from a list without using set().
Example: Input: [1,2,2,3,4,4] Output: [1,2,3,4]

```python
input = [1, 2, 2, 3, 4, 4]
unique = []

for item in input:
    if item not in unique:
        unique.append(item)

print(unique)
```
### Q7
Find the second largest number in a list.
Example: Input: [10,20,5,30,25] Output: 25

```python
input = [10,20,5,30,25]
largest = float('-inf')
second_largest = float('-inf')

for num in input:
	if num > largest:
		second_largest = largest
		largest = num
	elif largest > num and num > second_largest:
		second_largest = num
print(second_largest)
```
### Q8
Find all duplicate elements in a list.
Example: Input: [1,2,3,2,4,5,1] Output: [1,2]

check this again order of output is different
```python
input = [1, 2, 3, 2, 4, 5, 1]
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
```

### Q9
Rotate a list by K positions.
Example: Input: [1,2,3,4,5], K=2 Output: [4,5,1,2,3]

```python
input = [1, 2, 3, 4, 5]
K = 2

for _ in range(K):
    item = input.pop()
    input.insert(0, item)

print(input)
```

### Q10
Find the intersection of two lists.
Example: Input: [1,2,3,4] [3,4,5,6]
Output: [3,4]

```python
input1 = [1,2,3,4]
input2 = [3,4,5,6]

intersection  = list(set(input1) & set(input2))
print(intersection)
```

---

## Section C - Dictionary

### Q11
Count frequency of elements in a list using a dictionary.
Example: Input: [1,2,2,3,3,3] Output: {1:1, 2:2, 3:3}

```python
input = [1,2,2,3,3,3]
dict = {}
for item in input:
	if item not in dict:
		dict[item] = 1
	else:
		dict[item] += 1
print(dict)
```

### Q12
Find the key having the maximum value.
Example: {“A”:100,“B”:500,“C”:300}
Output: B

```python
input = {'A':100,'B':500,'C':300}

max_key = None
max_value = float('-inf')
for key, value in input.items():
	if value > max_value:
		max_key = key
		max_value = value
print(max_key)
```

### Q13

Reverse a dictionary.
Example: {“a”:1,“b”:2}
Output: {1:“a”,2:“b”}

```python
input = {'a': 1, 'b' : 2}
reversed = {}
for key, value in input.items():
	reversed[value] = key
print(reversed)
```

### Q14
Merge two dictionaries.
Example: d1={“a”:1} d2={“b”:2}
Output: {“a”:1,“b”:2}

```python
d1 = {'a' : 1}
d2 = {'b' : 2}

d1.update(d2)
print(d1)
```

### Q15
Count word frequency in a sentence using dictionary.
Example: Input: “python is good python is easy”
Output: { “python”:2, “is”:2, “good”:1, “easy”:1 }

```python
input = "python is good python is easy"

freq = {}
word_list = input.split()

for word in word_list:
	if word not in freq:
		freq[word] = 1
	else:
		freq[word] += 1
print(freq) 
```

---

## Section D - Loops

### Q16
Print the following pattern:
●          **

```python
spaces = 10  
stars = 2  
  
print("●", end="")  
  
for _ in range(spaces):  
    print(" ", end="")  
  
for _ in range(stars):  
    print("*", end="")  
  
print()
```
### Q17
Print multiplication table of a given number.
Example: Input: 5
Output: 5 x 1 = 5 … 5 x 10 = 50

```python
input = 5

for i in range(1, 11):
	print(f'{input} x {i} = {input*i}')
```
### Q18
Find factorial using for loop.
Input: 5 Output: 120

```python
input = 5
factorial = 1
for i in range(input, 0, -1):
	factorial *= i
print(factorial)
```

### Q19
Find all prime numbers between 1 and 100.

```python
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
```
### Q20
Generate Fibonacci series up to N terms.
Example: Input: 8
Output: 0 1 1 2 3 5 8 13

```python
n = 8
first = 0
second = 1

for i in range(n):
	print(first, end = " ")
	next_num = first + second
	first = second
	second = next_num

```

---

## Section E - Interview Coding Questions

### Q21
Find the first non-repeating number in a list.
Input: [1,2,3,4,5,1,2,3]
Output: 4

```python
nums = [1, 2, 3, 4, 5, 1, 2, 3]

counts = {}
for num in nums:
    if num in counts:
        counts[num] += 1
    else:
        counts[num] = 1

for num in nums:
    if counts[num] == 1:
        print(num)
        break

```
### Q22
Find the Nth non-repeating number in a list.
Input: [1,2,3,4,5,1,2,3] N = 2
Output: 5
Note - First non repeating is 4

```python
nums = [1, 2, 3, 4, 5, 1, 2, 3]
n = 2

counts = {}
for num in nums:
    if num in counts:
        counts[num] += 1
    else:
        counts[num] = 1

non_repeating_count = 0
for num in nums:
    if counts[num] == 1:
        non_repeating_count += 1
        if non_repeating_count == n:
            print(num)
            break
```

### Q23
Check whether two strings are anagrams.
Input: “listen” “silent”
Output: True

```python
str1 = "listen"
str2 = "silent"

is_anagram = sorted(str1) == sorted(str2)
print(is_anagram)	
```
### Q24
Find missing number from array.
Input: [1,2,3,5]
Output: 4

```python
input = [1,2,3,5]

for i in range(1, len(input) + 2):
	if i not in input:
		print(i)
		break
```

### Q25
Find top occurring element in a list.
Input: [1,2,2,3,3,3,4]
Output: 3

```python
nums = [1, 2, 2, 3, 3, 3, 4]

counts = {}
for num in nums:
    if num in counts:
        counts[num] += 1
    else:
        counts[num] = 1

top_num = None
max_count = 0

for num in counts:
    if counts[num] > max_count:
        max_count = counts[num]
        top_num = num

print(top_num)
```

Bonus: Explain the difference between:

- List vs tuple

| **List **                                                        | **Tuple **                                                       |
| ---------------------------------------------------------------- | ---------------------------------------------------------------- |
| **Mutable** <br>can add, remove, or change items after creation. | **Immutable** <br>once created, items cannot be modified.        |
| Uses more memory and is slightly slower to iterate over.         | Uses less memory and is faster; can be used as a dictionary key. |
- Dictionary vs Set

| **Dictionary **                                          | **Set **                                                                           |
| -------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Stores **key-value pairs** (maps unique keys to values). | Stores **unique single elements** only (no values, no duplicates).                 |
| Used for fast lookups by key (`d["a"]`).                 | Used for membership checks (`"a" in s`) and math operations (union, intersection). |
- Shallow Copy vs Deep Copy

|**Shallow Copy copy.copy(x)**|**Deep Copy copy.deepcopy(x)**|
|---|---|
|Creates a new outer container, but **shares references** to nested objects inside it.|Recursively creates **independent copies** of both the outer container and all nested objects.|
|Modifying a nested list inside the copy **affects** the original.|Modifying a nested list inside the copy **does not affect** the original.|

- is vs ==

|**is (Identity)**|**== (Equality)**|
|---|---|
|Checks if two variables point to the **exact same object in memory** (`id(a) == id(b)`).|Checks if two objects have the **same value/content**.|
|Best used for checking `None` (`x is None`).|Best used for comparing numbers, strings, lists, etc. (`[1, 2] == [1, 2]` is `True`).|
- append() vs extend()

|**list.append(x)**|**list.extend(iterable)**|
|---|---|
|Adds `x` as a **single element** at the end of the list (increases length by 1).|Unpacks `iterable` and adds **each element individually** (increases length by `len(x)`).|
|`[1, 2].append([3, 4])` → `[1, 2, [3, 4]]`|`[1, 2].extend([3, 4])` → `[1, 2, 3, 4]`|
