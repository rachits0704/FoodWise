USE foodwise;

-- Demonstration restaurants
INSERT INTO restaurants
(restaurant_id, restaurant_name, location)
VALUES
(1, 'FoodWise Demo Restaurant', 'London'),
(2, 'Mendeley Demo Restaurant', 'Historical Dataset');

-- Sample inventory records
INSERT INTO inventory
(restaurant_id, ingredient_name, quantity, unit, expiry_date)
VALUES
(1, 'Tomatoes', 10.00, 'kg', DATE_ADD(CURDATE(), INTERVAL 5 DAY)),
(1, 'Rice', 20.00, 'kg', DATE_ADD(CURDATE(), INTERVAL 30 DAY)),
(1, 'Milk', 5.00, 'L', DATE_ADD(CURDATE(), INTERVAL 3 DAY)),
(1, 'Potatoes', 15.00, 'kg', DATE_ADD(CURDATE(), INTERVAL 10 DAY)),
(1, 'Bread', 2.00, 'kg', DATE_SUB(CURDATE(), INTERVAL 1 DAY));

-- Sample food waste records
INSERT INTO food_waste
(restaurant_id, food_name, quantity, unit, reason, waste_date)
VALUES
(1, 'Tomatoes', 1.50, 'kg', 'Spoilage', CURDATE()),
(1, 'Rice', 2.00, 'kg', 'Overproduction', CURDATE()),
(1, 'Bread', 1.00, 'kg', 'Expired Food', CURDATE());

-- Sample sales records
INSERT INTO sales
(restaurant_id, food_name, quantity_sold, unit_price, sale_date)
VALUES
(1, 'Pizza', 25, 8.50, CURDATE()),
(1, 'Pasta', 20, 7.00, CURDATE()),
(1, 'Burger', 15, 6.50, CURDATE()),
(1, 'Chicken', 30, 9.00, CURDATE()),
(1, 'Fish', 12, 10.00, CURDATE());