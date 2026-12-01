def min_number(list):

    min_num = list[0]
    for n in list:
        if n < min_num:
            min_num = n

    return f'Minimum number in the list is {min_num}'

def max_number(list):

    max_num = list[0]
    for n in list:
        if n > max_num:
            max_num = n
    return f'Maximum number in the list is {max_num}'

def find_occurances(list, target):

    counter = 0
    for n in list:
        if n == target:
            counter += 1

    return f'Number of {target} in the list = {counter}'

def even_odd_numbers(list):

    even_nums = []
    odd_nums = []
    for n in list:
        if n % 2 == 0:
            even_nums.append(n)
        elif n % 2 != 0:
            odd_nums.append(n)

    return f'Even numbers in the list = {even_nums} and Odd numbers in the list = {odd_nums}'


def count_occurances(list):
    dict = {}

    for n in list:
        if n in dict:
            dict[n] = dict[n] + 1
        else:
            dict[n] = 1

    return dict


def most_occuring(dict):
    max_value = 0
    output = None
    for key in dict.keys():
        value = dict[key]
        if value > max_value:
            max_value = value
            output = key
    return output


def non_repeating(list):
    seen = set()
    not_repeating = []
    for n in list:  # O(n)
        if n not in seen:  # O(1) searching in set
            seen.add(n)  # O(1)
            not_repeating.append(n)  # O(1)
    return not_repeating
    # Overall O(1), Space complexity O(n)


def anagram_grouping(list):
    global key
    out = {}
    for ana in list:
        key = sorted(ana)
        key = ''.join(key)
        if key not in out:
            out[key] = [ana]
        else:
            out[key].append(ana)
    return out.values()


def first_non_repeating_char(list):
    # Write a program to find the first non-repeating character
    word = list[0]
    dict = {}
    for char in word:
        if char in dict:
            dict[char] = dict[char] + 1
        else:
            dict[char] = 1
    output = None
    for char in word:
        if dict[char] == 1:
            output = (char, dict[char])
            break
    return output


if __name__ == '__main__':

    numbers = [5,6,2,3,4,4]
    #
    # # Minimum number from the list
    min_number(numbers)
    #
    # # Maximum number from the list
    max_number(numbers)
    #
    # # Even and odd numbers from the list
    # even_odd_numbers(numbers)
    #
    # # Repeating 10 in the list
    # find_occurances(numbers, 4)
    #
    # # Repeating numbers in the list
    # seen = set()
    # repeating = []
    # for n in numbers:
    #     if n in seen and n not in repeating:
    #         repeating.append(n)
    #     seen.add(n)
    #
    # print(f'Repeating numbers in the list = {repeating}')

    numbers = [10, 20, 30, 10, 30, 21, 22, 25, 89, 30, 21, 55, 14, 26, 22]

    d = count_occurances(numbers)
    print(d)

    line = 'Hello World Hello USA Hello Nepal'
    words = line.split(' ')
    count_words = count_occurances(words)
    print(count_words)

    print(most_occuring(count_words))

    numbers = [1,2,2,3,4,4,5]
    expected_output = [1,2,3,4,5]

    # not_repeating()
    #
    # not_repeating = []
    # for n in numbers:  # O(n)
    #     if n not in not_repeating:  # O(n) searching in list
    #         not_repeating.append(n)  # O(1)
    # print(not_repeating)
    # # Overall O(n^2), Space Complexity O(n)

    num = [1,2,3,4,5]
    target = 4

    # Sum of 2 numbers from this list sum to the target

    for n in num: # O(n)
        for b in num: #O(n)
            if n + b == target and n != b: #O(1)
                print(n,b)
    # Overall O(n^2), Space complexity O(1)

    # Optimized
    pairs = []
    seen = set()
    for n in num:                      # 1, 2, 3    # O(n)
        diff = target - n              # diff = 3, diff = 2, diff = 1
        if diff in seen:               # False,   False, True    # O(1)
            pairs.append((diff, n))    # pairs = [(1, 3)]        #O(1)
        seen.add(n)                     # seen = {1,2}           #O(1)
    print(pairs)
    # Overall O(n), Space Complexity O(n)
    # Optimized data structure will add some space complexity.

    # Checking if 2 words are anagram
    #s1 = 'listen'
    #s2 = 'silent'
    s1 = 'abc'
    s2 = 'bda'

    print(sorted(s1) == sorted(s2))
    # Sorting time complexity = O(n log(n))
    # Fastest = O(1) --> O(log(n)) --> O(n) --> O(n log(n)) --> O(n^2)

    Input =  ['eat', 'tea', 'tan', 'ate', 'nat', 'bat']
    Output =  [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]

    anagram_grouping(Input)

    list1 = ['a','b','c']
    list2 = [1,2,3]
    output = {'a':1 , 'b':2, 'c':3}

    d = {}
    for i in range(len(list1)):
        key = list1[i]
        value = list2[i]
        d[key] = value
    print(d)

    aaa = ['aabbssbbfjugjgjo']

    print(first_non_repeating_char(aaa))

    #question
    input = 'aabcccccaaa'
    #output = 'a2b1c5a3'

    compress = []
    count = 1
    for i in range(1, len(input)):
        if input[i] == input[i - 1]:
            count = count + 1
        else:
            compress.append(input[i - 1] + str(count))
            count = 1
    compress.append(input[-1] + str(count))
    output = ''.join(compress)
    print(output)

    #question
    input = 'programming'
    #output = 'progamin'
    unique = []
    s = set()
    for i in input:
        if i not in unique:
            unique.append(i)
            s.add(i)
    output = ''.join(unique)
    print(output)

    """
    Question:  FizzBuzz - Print numbers from 1 to 100. 
                For multiples of 3, print 'Fizz'; for multiples of 5, 
                print 'Buzz'; and for multiples of both, print 'FizzBuzz'
    """

    for i in range(1, 101):
        if i % 3 == 0 and i % 5 == 0:
            print(f'{i} : FizzBuzz')
        elif i % 3 == 0:
            print(f'{i} : Fizz')
        elif i % 5 == 0:
            print(f'{i} : Buzz')

