-- One-time synthetic seed for the approved 15 event IDs (101..115).
-- Apply to a fresh database AFTER schema.sql with psql -1.
-- All examples below are invented demonstration data, not real sales.

INSERT INTO users (user_id, name, email, created_at) VALUES
(1, 'Alex Rivera', 'alex.rivera@example.test', '2026-07-01 12:00+00'),
(2, 'Sam Lee', 'sam.lee@example.test', '2026-07-02 12:00+00'),
(3, 'Morgan Chen', 'morgan.chen@example.test', '2026-07-03 12:00+00'),
(4, 'Taylor Kim', 'taylor.kim@example.test', '2026-07-04 12:00+00'),
(5, 'Jordan Patel', 'jordan.patel@example.test', '2026-07-05 12:00+00'),
(6, 'Casey Brooks', 'casey.brooks@example.test', '2026-07-06 12:00+00'),
(7, 'Riley Nguyen', 'riley.nguyen@example.test', '2026-07-07 12:00+00'),
(8, 'Avery Lopez', 'avery.lopez@example.test', '2026-07-08 12:00+00'),
(9, 'Jamie Wilson', 'jamie.wilson@example.test', '2026-07-09 12:00+00'),
(10, 'Skyler Davis', 'skyler.davis@example.test', '2026-07-10 12:00+00'),
(11, 'Quinn Garcia', 'quinn.garcia@example.test', '2026-07-11 12:00+00'),
(12, 'Drew Martin', 'drew.martin@example.test', '2026-07-12 12:00+00');

INSERT INTO venues (venue_id, name, address, city, capacity) VALUES
(1, 'North Hall', '100 Example Avenue', 'Los Angeles', 600),
(2, 'Civic Arena', '200 Sample Road', 'Los Angeles', 2000),
(3, 'Campus Center', '300 College Lane', 'Northridge', 500),
(4, 'Riverside Theater', '400 Demo Street', 'Pasadena', 900),
(5, 'Community Pavilion', '500 Test Boulevard', 'Burbank', 300);

-- event_id, venue_id, title, category, start_time (UTC), status
INSERT INTO events (event_id, venue_id, title, category, start_time, status) VALUES
(101, 1, 'AI and Data Futures Conference', 'conference', '2026-12-15 18:00+00', 'published'),
(102, 2, 'Rock and Indie Live Concert', 'concert', '2026-12-16 03:00+00', 'published'),
(103, 3, 'University Basketball Showcase', 'sporting_event', '2026-12-18 02:00+00', 'published'),
(104, 4, 'Campus Research Expo', 'university_event', '2026-12-19 17:00+00', 'published'),
(105, 5, 'Python Math Education Workshop', 'workshop', '2026-12-20 18:00+00', 'published'),
(106, 1, 'Neighborhood Park Cleanup and Recycling Day', 'community_event', '2026-12-21 18:00+00', 'published'),
(107, 2, 'Daytime Pop and Dance Festival', 'concert', '2027-01-08 21:00+00', 'published'),
(108, 3, 'Cybersecurity and Data Privacy Conference', 'conference', '2027-01-10 18:00+00', 'published'),
(109, 4, 'Digital Music Production Workshop', 'workshop', '2027-01-12 18:00+00', 'published'),
(110, 5, 'University Volleyball Invitational', 'sporting_event', '2027-01-16 18:00+00', 'published'),
(111, 1, 'Campus Career Fair', 'university_event', '2027-01-20 18:00+00', 'published'),
(112, 2, 'Community Food Drive', 'community_event', '2027-01-23 18:00+00', 'published'),
(113, 3, 'Acoustic Evening', 'concert', '2027-02-02 03:00+00', 'published'),
(114, 4, 'Sustainable Engineering and Clean Energy Conference', 'conference', '2027-02-06 18:00+00', 'published'),
(115, 5, 'Python Web API Development Workshop', 'workshop', '2027-02-10 18:00+00', 'published');

-- Two ticket types for each event: ID 1011/1012 through 1151/1152.
-- Event 102 General Admission and event 103 VIP have deliberately tight stock.
INSERT INTO ticket_types (ticket_type_id, event_id, name, price, capacity, sold_count)
SELECT e.event_id * 10 + cls.kind,
       e.event_id,
       cls.name,
       CASE WHEN cls.kind = 1
            THEN (40 + ((e.event_id - 101) % 5) * 10)::numeric(10,2)
            ELSE (100 + ((e.event_id - 101) % 5) * 25)::numeric(10,2)
       END,
       CASE
           WHEN e.event_id = 102 AND cls.kind = 1 THEN 10
           WHEN e.event_id = 103 AND cls.kind = 2 THEN 4
           WHEN cls.kind = 1 THEN 120
           ELSE 30
       END,
       0
FROM events AS e
CROSS JOIN (VALUES (1, 'General Admission'), (2, 'VIP')) AS cls(kind, name);

-- 45 paid synthetic orders spanning Aug-Nov 2026.
INSERT INTO orders (order_id, user_id, event_id, total_amount, status, created_at)
SELECT 1000 + g,
       1 + ((g - 1) % 12),
       101 + ((g - 1) % 15),
       0.00,
       'paid',
       TIMESTAMPTZ '2026-08-01 12:00+00'
          + (((g - 1) % 4) * INTERVAL '1 month')
          + ((g % 20) * INTERVAL '1 day')
FROM generate_series(1, 45) AS s(g);

-- Every order has a General Admission line; every third order also a VIP line.
INSERT INTO order_items
    (order_item_id, order_id, event_id, ticket_type_id, quantity, unit_price)
SELECT 2000 + (o.order_id - 1000),
       o.order_id, o.event_id, t.ticket_type_id,
       1 + ((o.order_id - 1000) % 3), t.price
FROM orders AS o
JOIN ticket_types AS t ON t.event_id = o.event_id AND t.name = 'General Admission';

INSERT INTO order_items
    (order_item_id, order_id, event_id, ticket_type_id, quantity, unit_price)
SELECT 3000 + (o.order_id - 1000),
       o.order_id, o.event_id, t.ticket_type_id,
       1, t.price
FROM orders AS o
JOIN ticket_types AS t ON t.event_id = o.event_id AND t.name = 'VIP'
WHERE (o.order_id - 1000) % 3 = 0;

-- Derive order totals and stock from inserted line items, not invented constants.
UPDATE orders AS o
SET total_amount = (
    SELECT COALESCE(SUM(oi.quantity * oi.unit_price), 0)::numeric(10,2)
    FROM order_items AS oi WHERE oi.order_id = o.order_id
);

UPDATE ticket_types AS t
SET sold_count = (
    SELECT COALESCE(SUM(oi.quantity), 0)::integer
    FROM order_items AS oi JOIN orders AS o ON o.order_id = oi.order_id
    WHERE oi.ticket_type_id = t.ticket_type_id AND o.status = 'paid'
);

INSERT INTO payments (payment_id, order_id, amount, status, paid_at)
SELECT 2000 + o.order_id,
       o.order_id, o.total_amount, 'succeeded', o.created_at + INTERVAL '2 minutes'
FROM orders AS o;

-- Explicit synthetic IDs must not collide with later GENERATED identity values.
SELECT setval(pg_get_serial_sequence('users', 'user_id'),
              (SELECT MAX(user_id) FROM users), true);
SELECT setval(pg_get_serial_sequence('venues', 'venue_id'),
              (SELECT MAX(venue_id) FROM venues), true);
SELECT setval(pg_get_serial_sequence('ticket_types', 'ticket_type_id'),
              (SELECT MAX(ticket_type_id) FROM ticket_types), true);
SELECT setval(pg_get_serial_sequence('orders', 'order_id'),
              (SELECT MAX(order_id) FROM orders), true);
SELECT setval(pg_get_serial_sequence('order_items', 'order_item_id'),
              (SELECT MAX(order_item_id) FROM order_items), true);
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'),
              (SELECT MAX(payment_id) FROM payments), true);