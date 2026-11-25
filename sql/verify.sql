-- Run after schema + seed. Raises errors on incorrect data.
-- Seed counts are team choices, not professor-mandated minimums.
DO $$
DECLARE
    actual_events INTEGER;
BEGIN
    IF (SELECT COUNT(*) FROM users) <> 12 THEN
        RAISE EXCEPTION 'Expected 12 users';
    END IF;
    IF (SELECT COUNT(*) FROM venues) <> 5 THEN
        RAISE EXCEPTION 'Expected 5 venues';
    END IF;
    IF (SELECT COUNT(*) FROM events) <> 15 THEN
        RAISE EXCEPTION 'Expected 15 events';
    END IF;
    IF (SELECT COUNT(*) FROM ticket_types) <> 30 THEN
        RAISE EXCEPTION 'Expected 30 ticket types';
    END IF;
    IF (SELECT COUNT(*) FROM orders) <> 45 THEN
        RAISE EXCEPTION 'Expected 45 seeded orders';
    END IF;
    IF (SELECT COUNT(*) FROM order_items) <> 60 THEN
        RAISE EXCEPTION 'Expected 60 seeded order items';
    END IF;
    IF (SELECT COUNT(*) FROM payments) <> 45 THEN
        RAISE EXCEPTION 'Expected 45 seeded payments';
    END IF;
    IF EXISTS (
        SELECT 1 FROM events
        WHERE event_id NOT BETWEEN 101 AND 115
    ) OR EXISTS (
        SELECT g FROM generate_series(101, 115) AS g
        EXCEPT SELECT event_id FROM events
    ) THEN
        RAISE EXCEPTION 'SQL event IDs do not match manifest range 101..115';
    END IF;
    IF EXISTS (
        SELECT 1 FROM ticket_types
        WHERE sold_count < 0 OR sold_count > capacity
    ) THEN
        RAISE EXCEPTION 'Inventory outside valid bounds';
    END IF;
    IF EXISTS (
        SELECT 1 FROM ticket_types AS t
        WHERE t.sold_count <> (
            SELECT COALESCE(SUM(oi.quantity), 0)::integer
            FROM order_items AS oi
            JOIN orders AS o ON o.order_id = oi.order_id
            WHERE oi.ticket_type_id = t.ticket_type_id AND o.status = 'paid'
        )
    ) THEN
        RAISE EXCEPTION 'Sold count does not match paid order items';
    END IF;
    IF EXISTS (
        SELECT 1 FROM orders AS o
        WHERE o.total_amount <> (
            SELECT COALESCE(SUM(oi.quantity * oi.unit_price), 0)
            FROM order_items AS oi WHERE oi.order_id = o.order_id
        )
    ) THEN
        RAISE EXCEPTION 'Order totals do not match line items';
    END IF;
    IF EXISTS (
        SELECT 1 FROM orders AS o
        LEFT JOIN payments AS p ON p.order_id = o.order_id
        WHERE o.status = 'paid'
          AND (p.payment_id IS NULL OR p.status <> 'succeeded'
               OR p.amount <> o.total_amount)
    ) THEN
        RAISE EXCEPTION 'A paid order has missing, failed or inconsistent payment';
    END IF;
    IF EXISTS (
        SELECT 1 FROM order_items AS oi
        JOIN orders AS o ON o.order_id = oi.order_id
        JOIN ticket_types AS t ON t.ticket_type_id = oi.ticket_type_id
        WHERE oi.event_id <> o.event_id OR oi.event_id <> t.event_id
    ) THEN
        RAISE EXCEPTION 'Order item event mismatch';
    END IF;
    RAISE NOTICE 'PASS: seed counts, event IDs, stock, totals, payments, integrity';
END $$;

SELECT 'users' AS entity, COUNT(*) AS n FROM users
UNION ALL SELECT 'venues', COUNT(*) FROM venues
UNION ALL SELECT 'events', COUNT(*) FROM events
UNION ALL SELECT 'ticket_types', COUNT(*) FROM ticket_types
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'payments', COUNT(*) FROM payments;

SELECT e.event_id, e.category, e.title
FROM events AS e ORDER BY e.event_id;