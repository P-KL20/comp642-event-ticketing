-- Apply proposed synthetic event-title alignment to an EXISTING
-- local ticketing database.
--
-- Do not use this as the initial seed.
-- Never run against a database other than the intended
-- development database.
--
-- Source: MongoDB sample event concepts supplied by Brandon.
-- Preserve event IDs, categories, prices, inventory, and orders.

BEGIN;

DO $$
BEGIN
    IF current_database() <> 'ticketing' THEN
        RAISE EXCEPTION 'Wrong database: expected ticketing';
    END IF;

    IF (SELECT COUNT(*) FROM events) <> 15
       OR (SELECT COUNT(*) FROM events
           WHERE event_id BETWEEN 101 AND 115) <> 15 THEN
        RAISE EXCEPTION
            'Event catalog differs from the expected 15-event seed; inspect before updating';
    END IF;
END
$$;

UPDATE events AS e
SET
    title = updated.title,
    start_time = CASE
        WHEN e.event_id = 107
            THEN TIMESTAMPTZ '2027-01-08 21:00+00'
        ELSE e.start_time
    END
FROM (
    VALUES
        (102, 'Rock and Indie Live Concert'),
        (105, 'Python Math Education Workshop'),
        (106, 'Neighborhood Park Cleanup and Recycling Day'),
        (107, 'Daytime Pop and Dance Festival'),
        (108, 'Cybersecurity and Data Privacy Conference'),
        (109, 'Digital Music Production Workshop'),
        (110, 'University Volleyball Invitational'),
        (111, 'Campus Career Fair'),
        (112, 'Community Food Drive'),
        (114, 'Sustainable Engineering and Clean Energy Conference'),
        (115, 'Python Web API Development Workshop')
) AS updated(event_id, title)
WHERE e.event_id = updated.event_id;

COMMIT;