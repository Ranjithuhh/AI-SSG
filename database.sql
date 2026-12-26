CREATE DATABASE event_registration_db;

USE event_registration_db;

SELECT DATABASE();

SHOW DATABASES;

SHOW TABLES;

CREATE TABLE events (
    event_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    date DATE NOT NULL,
    slot VARCHAR(2) NOT NULL,
    venue VARCHAR(100) NOT NULL,
    seats INT NOT NULL,
    fee DECIMAL(10,2) NOT NULL
);

CREATE TABLE registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    regno VARCHAR(20) NOT NULL,
    event_id VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    dept VARCHAR(50) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    status VARCHAR(15) NOT NULL,
    UNIQUE (regno, event_id),
    FOREIGN KEY (event_id) REFERENCES events(event_id)
);

SHOW TABLES;

INSERT INTO events
(event_id, name, date, slot, venue, seats, fee)
VALUES
('E01', 'Paper Presentation', '2026-10-24', 'FN', 'Seminar Hall', 60, 150),
('E02', 'Python Workshop', '2026-10-25', 'AN', 'Computer Lab', 40, 100),
('E03', 'AI and ML Expo', '2026-10-26', 'FN', 'Main Auditorium', 80, 200),
('E04', 'Project Contest', '2026-10-27', 'AN', 'Innovation Hub', 30, 250),
('E05', 'Tech Quiz', '2026-10-28', 'FN', 'Room 204', 50, 50);

SELECT * FROM event_registration_db.events;
SELECT * FROM registrations;

-- All events
SELECT * FROM events;

-- All registrations
SELECT * FROM registrations;

-- Registration count by event and status
SELECT event_id, status, COUNT(*) AS total
FROM registrations
GROUP BY event_id, status;

-- Total fees collected
SELECT SUM(e.fee) AS total_fees
FROM registrations r
JOIN events e ON r.event_id = e.event_id
WHERE r.status = 'REGISTERED';