
**Merge Two Dictionaries**
Write a Python function to merge two dictionaries.  
Input: {'a': 1, 'b': 2}, {'b': 3, 'c': 4}  
Output: {'a': 1, 'b': 3, 'c': 4}

```python
d1 = {'a': 1, 'b' : 2}
d2 = {'b': 3, 'c' : 4}

d1.update(d2)
print(d1)
```

**Reverse a String**
Question: Write a function to reverse a given string.  
Example:  
Input: 'hello'  
Output: 'olleh'

```python
input = 'hello'
reversed = ""
for char in input:
	reversed = char + reversed
print(reversed)
```

```python
input = 'hello'
reversed = input[::-1]
print(reversed)
```

**Check if a String is a Palindrome**
Question: Determine whether a given string is a palindrome (the same forward and backward).  
Example:  
Input: 'madam'  
Output: True

```python
input = 'madam'
reversed = ""
for char in input:
	reversed = char + reversed
if reversed == input:
	print(True)
else:
	print(False)
```

 **Find the Missing Number in a List**
Question: Given a list of numbers from 1 to n with one number missing, find the missing number.  
Example:  
Input: [1, 2, 4, 5]  
Output: 3

```python
input = [1,2,4,5]

for i in range(1, len(input) + 2):
	if i not in input:
		print(i)
		break
```
