
Q1
SELECT name, bonus
FROM Employee e 
JOIN Bonus b 
	ON e.empID = b.empID
WHERE bonus < 1000;

Q2.
SELECT name
FROM Customer
WHERE referee_id != 2;

Q3.
SELECT class
FROM Courses
GROUP BY class
HAVING count(*) >= 5;

Q4.
SELECT name
FROM SalesPerson
WHERE sales_id NOT IN 
					( SELECT o.sales_id
					 FROM Orders o
					 JOIN Company c 
						ON o.comp_id = c.comp_id
					 WHERE c.name = 'RED');
