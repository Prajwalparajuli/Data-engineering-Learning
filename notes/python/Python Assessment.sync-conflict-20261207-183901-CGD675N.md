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
output = None
for char in input:
	if dict[char] == 1:
		print(char, dict[char])
		break
```

### Q3
Check if a string is a palindrome.
Example: Input: “madam” Output: True

```python
input = 'madam'
temp = []
for char in input:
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
input = [1,2,2,3,4,4]
unique = []
seen = set()
for item in input:
	if item not in seen:
		seen.add(item)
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
input = [1,2,3,2,4,5,1]
duplicate = []
counts = {}
for item in input:
	if item not in counts:
		counts[item] = 1
	else:
		counts[item] += 1

for item in counts:
	if couunts[item] > 1
		duplicate.append(item)
print(duplicate)
```

### Q9
Rotate a list by K positions.
Example: Input: [1,2,3,4,5], K=2 Output: [4,5,1,2,3]

```python
input = [1,2,3,4,5]
K = 2
for _ in range(K):
	item = input.pop()
	input.insert(0,item)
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

```
### Q17
Print multiplication table of a given number.
Example: Input: 5
Output: 5 x 1 = 5 … 5 x 10 = 50

### Q18
Find factorial using for loop.
Input: 5 Output: 120

### Q19
Find all prime numbers between 1 and 100.

### Q20
Generate Fibonacci series up to N terms.
Example: Input: 8
Output: 0 1 1 2 3 5 8 13

---

## Section E - Interview Coding Questions

### Q21
Find the first non-repeating number in a list.
Input: [1,2,3,4,5,1,2,3]
Output: 4


### Q22
Find the Nth non-repeating number in a list.
Input: [1,2,3,4,5,1,2,3] N = 2
Output: 5
Note - First non repeating is 4

### Q23
Check whether two strings are anagrams.
Input: “listen” “silent”
Output: True

### Q24
Find missing number from array.
Input: [1,2,3,5]
Output: 4

### Q25
Find top occurring element in a list.
Input: [1,2,2,3,3,3,4]
Output: 3

Bonus: Explain the difference between:

●       List vs Tuple

●       Dictionary vs Set

●       Shallow Copy vs Deep Copy

●       is vs ==

●       append() vs extend()