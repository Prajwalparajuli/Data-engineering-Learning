## Problem 1
Table: Cinema

| Column Name | Type    |
|-------------|---------|
| id          | int     |
| movie       | varchar |
| description | varchar |
| rating      | float   |

- id is the primary key for this table.
- Each row contains information about the name of a movie, its genre, and its rating.
- rating is a 2 decimal places float in the range [0, 10]
  
**Write an SQL query to report the movies with an odd-numbered ID and a description that is not "boring".
Return the result table ordered by rating in descending order.**

The query result format is in the following example.

Example 1:

Input: 

Cinema table:

| id | movie      | description | rating |
|----|------------|-------------|--------| 
| 1  | War        | great 3D    | 8.9    |
| 2  | Science    | fiction     | 8.5    |
| 3  | irish      | boring      | 6.2    |
| 4  | Ice song   | Fantacy     | 8.6    |
| 5  | House card | Interesting | 9.1    |

Output: 

| id | movie      | description | rating |
|----|------------|-------------|--------|
| 5  | House card | Interesting | 9.1    |
| 1  | War        | great 3D    | 8.9    |

Explanation: 

We have three movies with odd-numbered IDs: 1, 3, and 5. The movie with ID = 3 is boring so we do not include it in the answer.

```sql
SELECT *
FROM Cinema
WHERE 
    id % 2 = 1 
    AND 
    description != 'boring'
ORDER BY rating DESC;
```

## Problem 2

Table: ActorDirector

| Column Name | Type |
|-------------|------|
| actor_id    | int  |
| director_id | int  |
| timestamp   | int  |

- timestamp is the primary key column for this table.
  
**Write a SQL query for a report that provides the pairs (actor_id, director_id) where the actor has cooperated with the director at least three times.
Return the result table in any order.**

The query result format is in the following example.
 
Example 1:
Input: 
ActorDirector table:

| actor_id | director_id | timestamp |
|----------|-------------|-----------|
| 1        | 1           | 0         |
| 1        | 1           | 1         |
| 1        | 1           | 2         |
| 1        | 2           | 3         |
| 1        | 2           | 4         |
| 2        | 1           | 5         |
| 2        | 1           | 6         |

Output: 

| actor_id | director_id |
|----------|-------------|
| 1        | 1           |

Explanation: The only pair is (1, 1) where they cooperated exactly 3 times.

```sql
SELECT actor_id, director_id
FROM ActorDirector
GROUP BY actor_id, director_id
HAVING COUNT(*) >= 3;
```

## Problem 3

Table: Sales

| Column Name | Type |
|-------------|------|
| sale_id     | int  |
| product_id  | int  |
| year        | int  |
| quantity    | int  |
| price       | int  |

- (sale_id, year) is the primary key of this table.
- product_id is a foreign key to Product table.
- Each row of this table shows a sale on the product product_id in a certain year.
- Note that the price is per unit.
 
Table: Product

| Column Name  | Type    |
|--------------|---------|
| product_id   | int     |
| product_name | varchar |

- product_id is the primary key of this table.
- Each row of this table indicates the product name of each product.

**Write an SQL query that reports the product_name, year, and price for each sale_id in the Sales table.
Return the resulting table in any order.**

The query result format is in the following example.
 
Example 1:
Input: 
Sales table:

| sale_id | product_id | year | quantity | price |
|---------|------------|------|----------|-------| 
| 1       | 100        | 2008 | 10       | 5000  |
| 2       | 100        | 2009 | 12       | 5000  |
| 7       | 200        | 2011 | 15       | 9000  |

Product table:

| product_id | product_name |
|------------|--------------|
| 100        | Nokia        |
| 200        | Apple        |
| 300        | Samsung      |

Output: 

| product_name | year | price |
|--------------|------|-------|
| Nokia        | 2008 | 5000  |
| Nokia        | 2009 | 5000  |
| Apple        | 2011 | 9000  |

Explanation: 
- From sale_id = 1, we can conclude that Nokia was sold for 5000 in the year 2008.
- From sale_id = 2, we can conclude that Nokia was sold for 5000 in the year 2009.
- From sale_id = 7, we can conclude that Apple was sold for 9000 in the year 2011.

```sql
SELECT s.product_name, s.year, s.price 
FROM Sales s
JOIN Product p 
    ON s.product_id = p.product_id;
```

## Problem 4

Table: Project

| Column Name | Type |
|-------------|------|
| project_id  | int  |
| employee_id | int  |

- (project_id, employee_id) is the primary key of this table.
- employee_id is a foreign key to Employee table.
- Each row of this table indicates that the employee with employee_id is working on the project with project_id.
 
Table: Employee

| Column Name      | Type    |
|------------------|---------|
| employee_id      | int     |
| name             | varchar |
| experience_years | int     |

employee_id is the primary key of this table.
Each row of this table contains information about one employee.
  
**Write an SQL query that reports all the projects that have the most employees.
Return the result table in any order.**

The query result format is in the following example.
 
Example 1:
Input: 
Project table:

| project_id | employee_id |
|------------|-------------|
| 1          | 1           |
| 1          | 2           |
| 1          | 3           |
| 2          | 1           |
| 2          | 4           |

Employee table:

| employee_id | name   | experience_years |
|-------------|--------|------------------|
| 1           | Khaled | 3                |
| 2           | Ali    | 2                |
| 3           | John   | 1                |
| 4           | Doe    | 2                |

Output: 

| project_id |
|------------|
| 1          |

Explanation: The first project has 3 employees while the second one has 2.

```sql
WITH Projectcounts AS (
    SELECT project_id,
           RANK() OVER (ORDER BY COUNT(employee_id) DESC) AS rank
    FROM Project
    GROUP BY project_id
)
SELECT project_id
FROM Projectcounts
WHERE rank = 1;
```
## Problem 5
Table: Employee

| Column Name  | Type    |
|--------------|---------|
| id           | int     |
| name         | varchar |
| salary       | int     |
| departmentId | int     |
- In SQL, id is the primary key column for this table.
- departmentId is a foreign key (join key in Pandas) of the ID from the Department table.
- Each row of this table indicates the ID, name, and salary of an employee. 
- It also contains the ID of their department.
 
Table: Department

| Column Name | Type    |
|-------------|---------|
| id          | int     |
| name        | varchar |
In SQL, id is the primary key column for this table. It is guaranteed that department name is not NULL.
Each row of this table indicates the ID of a department and its name.

Find employees who have the highest salary in each of the departments.
Return the result table in any order.
The result format is in the following example.
 
Example 1:
Input: 
Employee table:

| id | name  | salary | departmentId |
|----|-------|--------|--------------|
| 1  | Joe   | 70000  | 1            |
| 2  | Jim   | 90000  | 1            |
| 3  | Henry | 80000  | 2            |
| 4  | Sam   | 60000  | 2            |
| 5  | Max   | 90000  | 1            |

Department table:

| id | name  |
|----|-------|
| 1  | IT    |
| 2  | Sales |

Output: 

| Department | Employee | Salary |
|------------|----------|--------|
| IT         | Jim      | 90000  |
| Sales      | Henry    | 80000  |
| IT         | Max      | 90000  |

Explanation: Max and Jim both have the highest salary in the IT department and Henry has the highest salary in the Sales department.


```sql
WITH salary_ranking AS (SELECT d.name AS Department,
                               e.name AS Employee, 
                               e.salary AS Salary,
                               DENSE_RANK () OVER(PARTITION BY d.name ORDER BY e.salary DESC) AS salary_rank
                        FROM Employee e
                        JOIN Department d 
                            ON e.departmentID = d.id)
SELECT Department, Employee, Salary
FROM salary_ranking
WHERE salary_rank = 1;

```
## Problem 6

Table: Employee

| Column Name | Type    |
|-------------|---------|
| id          | int     |
| name        | varchar |
| department  | varchar |
| managerId   | int     |

- In SQL, id is the primary key column for this table.
- Each row of this table indicates the name of an employee, their department, and the id of their manager.
- If managerId is null, then the employee does not have a manager.
- No employee will be the manager of themself.

**Find the managers with at least five direct reports.**

Return the result table in any order.

The result format is in the following example.
 
Example 1:
Input: 
Employee table:

| id  | name  | department | managerId |
|-----|-------|------------|-----------|
| 101 | John  | A          | None      |
| 102 | Dan   | A          | 101       |
| 103 | James | A          | 101       |
| 104 | Amy   | A          | 101       |
| 105 | Anne  | A          | 101       |
| 106 | Ron   | B          | 101       |

Output: 

| name |
|------|
| John |

```sql
SELECT name 
FROM Employee 
WHERE id IN (
    SELECT managerId
    FROM Employee
    GROUP BY managerId
    HAVING COUNT(*) >= 5
    );
```

## Problem 7
Table: Insurance

| Column Name | Type  |
| ----------- | ----- |
| pid         | int   |
| tiv_2015    | float |
| tiv_2016    | float |
| lat         | float |
| lon         | float |
- pid is the primary key column for this table.
- Each row of this table contains information about one policy where:
- pid is the policyholder's policy ID.
- tiv_2015 is the total investment value in 2015 and tiv_2016 is the total investment value in 2016.
- lat is the latitude of the policy holder's city. It's guaranteed that lat is not NULL.
- lon is the longitude of the policy holder's city. It's guaranteed that lon is not NULL.

Write an SQL query to report the sum of all total investment values in 2016 tiv_2016, for all policyholders who:
- have the same tiv_2015 value as one or more other policyholders, and
- are not located in the same city like any other policyholder (i.e., the (lat, lon) attribute pairs must be unique).

The query result format is in the following example.
**Example 1:**
**Input:** 
Insurance table:

| pid | tiv_2015 | tiv_2016 | lat | lon |
| --- | -------- | -------- | --- | --- |
| 1   | 10       | 5        | 10  | 10  |
| 2   | 20       | 20       | 20  | 20  |
| 3   | 10       | 30       | 20  | 20  |
| 4   | 10       | 40       | 40  | 40  |

**Output:** 

| tiv_2016 |
|---|
| 45.00    |

**Explanation:** 
The first record in the table, like the last record, meets both of the two criteria.
The tiv_2015 value 10 is the same as the third and fourth records, and its location is unique.
The second record does not meet any of the two criteria. Its tiv_2015 is not like any other policyholders and its location is the same as the third record, which makes the third record fail, too.
So, the result is the sum of tiv_2016 of the first and last record, which is 45.

```sql
WITH policy_counts AS(
	SELECT tiv_2016,
			COUNT(*) OVER(PARTITION BY tiv_2015) AS tiv_2015_count,
			COUNT(*) OVER(PARTITION BY lat, lon) AS city_count
	FROM Insurance)
SELECT SUM(tiv_2016) as tiv_2016
FROM policy_counts
WHERE tiv_2015_count > 1 AND city_count = 1;

```

## Problem 8

Table: Orders

| Column Name     | Type     |
| --------------- | -------- |
| order_number    | int      |
| customer_number | int      |
- order_number is the primary key (column with unique values) for this table.
- This table contains information about the order ID and the customer ID.

Write a solution to find the customer_number for the customer who has placed **the largest number of orders**.

The test cases are generated so that **exactly one customer** will have placed more orders than any other customer.

The result format is in the following example.
**Example 1:**
**Input:** 
Orders table:

| order_number | customer_number |
| ------------ | --------------- |
| 1            | 1               |
| 2            | 2               |
| 3            | 3               |
| 4            | 3               |

**Output:** 

| customer_number |
|---|
| 3               |

**Explanation:** 

The customer with number 3 has two orders, which is greater than either customer 1 or 2 because each of them only has one order. 

So the result is customer_number 3.

```sql
SELECT customer_number
FROM Orders
GROUP BY customer_number
ORDER BY COUNT(*) DESC
LIMIT 1;
```

If there might be tie between customers on who has placed the most orders

```sql
WITH order_counts AS(
	SELECT customer_number,
			DENSE_RANK() OVER(ORDER BY COUNT(order_number) DESC) AS rank
	FROM Orders
	GROUP BY customer_number)
SELECT customer_number
FROM order_counts
WHERE rank = 1;
```