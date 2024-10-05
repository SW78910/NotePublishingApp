-- Insert users
INSERT INTO users (first_name, last_name, email, password, unique_id, confirmed, super_admin, admin, blocked)
VALUES
('user1', 'Doe', 'user1@example.com', 'password1', 'unique_id_1', TRUE, FALSE, FALSE, FALSE),
('user2', 'Doe', 'user2@example.com', 'password2', 'unique_id_2', TRUE, FALSE, FALSE, FALSE),
('user3', 'Beam', 'user3@example.com', 'password3', 'unique_id_3', TRUE, FALSE, FALSE, FALSE),
('user4', 'User', 'admin@example.com', 'password4', 'unique_id_4', TRUE, FALSE, TRUE, FALSE); -- This user will be linked to the admin email

-- Insert an admin email corresponding to one of the users (user4 in this case)
INSERT INTO admin_emails (email) VALUES ('admin@example.com');
INSERT INTO admin_emails (email) VALUES ('user10@yellowbird.com');