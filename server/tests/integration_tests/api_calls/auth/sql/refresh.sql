-- Insert users
INSERT INTO users (first_name, last_name, email, password, unique_id, confirmed, super_admin, admin, blocked)
VALUES
('user1', 'Doe', 'user1@example.com',
 '$pbkdf2-sha256$i=600000,l=32$dpOXxkLkFCDuK7gqonZ91Q$wve50KjvuVxQmd7RqaULAzF8yJee3G9453gGz/3ZVgM',
 'unique_id_1', TRUE, FALSE, FALSE, FALSE),
('user2', 'Doe', 'user2@example.com',
 '$pbkdf2-sha256$i=600000,l=32$dpOXxkLkFCDuK7gqonZ91Q$wve50KjvuVxQmd7RqaULAzF8yJee3G9453gGz/3ZVgM',
 'unique_id_2', TRUE, FALSE, FALSE, FALSE),
('user3', 'Beam', 'user3@example.com',
 '$pbkdf2-sha256$i=600000,l=32$dpOXxkLkFCDuK7gqonZ91Q$wve50KjvuVxQmd7RqaULAzF8yJee3G9453gGz/3ZVgM',
 'unique_id_3', FALSE, FALSE, FALSE, FALSE), -- not confirmed
('user4', 'User', 'user4@example.com',
 '$pbkdf2-sha256$i=600000,l=32$dpOXxkLkFCDuK7gqonZ91Q$wve50KjvuVxQmd7RqaULAzF8yJee3G9453gGz/3ZVgM',
 'unique_id_4', TRUE, FALSE, TRUE, TRUE); -- blocked

INSERT INTO roles (name) VALUES ('admin');
INSERT INTO roles (name) VALUES ('student');
INSERT INTO roles (name) VALUES ('teacher');

-- assign all roles to user1
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (1, 1, '2023-01-01 00:00:00');
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (1, 2, '2023-01-01 00:00:00');
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (1, 3, '2023-01-01 00:00:00');

-- only assign student role to user2
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (2, 2, '2023-01-01 00:00:00');

-- only assign student role to user3
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (3, 2, '2023-01-01 00:00:00');

-- only assign student role to user4
INSERT INTO user_roles (user_id, role_id, date_assigned) VALUES (4, 2, '2023-01-01 00:00:00');

-- assign user session to user1
-- INSERT INTO user_sessions (
--     user_id,
--     token_id,
--     refresh_token_id,
--     token_expires,
--     refresh_token_expires,
--     role,
--     date_created
-- )
-- VALUES
-- (1, 'token_id_1', 'refresh_token_id_1', '2023-01-01 00:00:00', '2023-01-01 00:00:00', 'admin', '2023-01-01 00:00:00');
--
--
-- INSERT INTO user_sessions (
--     user_id,
--     token_id,
--     refresh_token_id,
--     token_expires,
--     refresh_token_expires,
--     role,
--     date_created
-- )
-- VALUES
-- (2, 'token_id_2', 'refresh_token_id_2', '2023-01-01 00:00:00', NOW(), 'admin', '2023-01-01 00:00:00');
