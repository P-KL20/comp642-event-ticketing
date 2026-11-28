-- Phase 1 required queries. Run with psql, not a generic SQL-only runner.
-- Change these four sample inputs when demonstrating different cases.
\set venue_id 1
\set user_id 1
\set event_id 101
\set revenue_threshold 300.00

\echo 'SQL-01: Events at a particular venue'
SELECT e.event_id, e.title, e.category, e.start_time, e.status,
       v.venue_id, v.name AS venue_name, v.city
FROM events AS e
JOIN venues AS v ON v.venue_id = e.venue_id
WHERE v.venue_id = :venue_id
ORDER BY e.start_time, e.event_id;

\echo 'SQL-02: Tickets purchased by a particular user (paid orders only)'
SELECT u.user_id, u.name AS customer_name,
       o.order_id, o.created_at, e.event_id, e.title AS event_title,
       t.ticket_type_id, t.name AS ticket_type,
       oi.quantity, oi.unit_price,
       (oi.quantity * oi.unit_price)::numeric(10,2) AS line_total
FROM users AS u
JOIN orders AS o ON o.user_id = u.user_id AND o.status = 'paid'
JOIN payments AS p ON p.order_id = o.order_id AND p.status = 'succeeded'
JOIN events AS e ON e.event_id = o.event_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN ticket_types AS t ON t.ticket_type_id = oi.ticket_type_id
WHERE u.user_id = :user_id
ORDER BY o.created_at, o.order_id, t.ticket_type_id;

\echo 'SQL-03: Total paid tickets sold per event (including events with zero sales)'
SELECT e.event_id, e.title,
       COALESCE(SUM(oi.quantity), 0)::bigint AS total_tickets_sold
FROM events AS e
LEFT JOIN orders AS o ON o.event_id = e.event_id AND o.status = 'paid'
    AND EXISTS (
        SELECT 1 FROM payments AS p
        WHERE p.order_id = o.order_id AND p.status = 'succeeded'
    )
LEFT JOIN order_items AS oi ON oi.order_id = o.order_id
GROUP BY e.event_id, e.title
ORDER BY total_tickets_sold DESC, e.event_id;

\echo 'SQL-04: Remaining inventory for a particular event'
SELECT e.event_id, e.title, t.ticket_type_id, t.name AS ticket_type,
       t.capacity, t.sold_count,
       (t.capacity - t.sold_count) AS remaining_inventory
FROM events AS e
JOIN ticket_types AS t ON t.event_id = e.event_id
WHERE e.event_id = :event_id
ORDER BY t.ticket_type_id;

\echo 'SQL-05: Successful paid payment revenue per event (including zero sales)'
SELECT e.event_id, e.title,
       COALESCE(SUM(p.amount), 0)::numeric(14,2) AS total_revenue
FROM events AS e
LEFT JOIN orders AS o ON o.event_id = e.event_id AND o.status = 'paid'
LEFT JOIN payments AS p ON p.order_id = o.order_id AND p.status = 'succeeded'
GROUP BY e.event_id, e.title
ORDER BY total_revenue DESC, e.event_id;

\echo 'SQL-06: Customers ranked by total tickets purchased'
SELECT u.user_id, u.name,
       COALESCE(SUM(oi.quantity), 0)::bigint AS tickets_purchased
FROM users AS u
LEFT JOIN orders AS o ON o.user_id = u.user_id AND o.status = 'paid'
    AND EXISTS (
        SELECT 1 FROM payments AS p
        WHERE p.order_id = o.order_id AND p.status = 'succeeded'
    )
LEFT JOIN order_items AS oi ON oi.order_id = o.order_id
GROUP BY u.user_id, u.name
ORDER BY tickets_purchased DESC, u.user_id;

\echo 'SQL-07: Events with REVENUE exceeding the monetary threshold'
SELECT e.event_id, e.title,
       SUM(p.amount)::numeric(14,2) AS total_revenue
FROM events AS e
JOIN orders AS o ON o.event_id = e.event_id AND o.status = 'paid'
JOIN payments AS p ON p.order_id = o.order_id AND p.status = 'succeeded'
GROUP BY e.event_id, e.title
HAVING SUM(p.amount) > CAST(:revenue_threshold AS NUMERIC(14,2))
ORDER BY total_revenue DESC, e.event_id;

\echo 'SQL-08: Monthly successful payment revenue (UTC calendar months)'
SELECT date_trunc('month', p.paid_at AT TIME ZONE 'UTC')::date
           AS revenue_month_utc,
       COUNT(*)::bigint AS successful_payments,
       SUM(p.amount)::numeric(14,2) AS total_revenue
FROM payments AS p
JOIN orders AS o ON o.order_id = p.order_id
WHERE p.status = 'succeeded' AND o.status = 'paid'
GROUP BY date_trunc('month', p.paid_at AT TIME ZONE 'UTC')::date
ORDER BY revenue_month_utc;