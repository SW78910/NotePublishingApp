-- Insert users
INSERT INTO "user" (uuid, name, email, password, confirmed, deleted)
VALUES
('unique_id_1', 'user1', 'user1@example.com',
 '$2b$12$AzesAG8eRtEH3cSQbl/VDer7y1h0/m9mjZP4XZa1Y7A9wq1J9HzF2',
 TRUE, FALSE),
('unique_id_2', 'user2', 'user2@example.com',
 '$2b$12$AzesAG8eRtEH3cSQbl/VDer7y1h0/m9mjZP4XZa1Y7A9wq1J9HzF2',
 TRUE, FALSE),
('unique_id_3', 'user3', 'user3@example.com',
 '$2b$12$AzesAG8eRtEH3cSQbl/VDer7y1h0/m9mjZP4XZa1Y7A9wq1J9HzF2',
 FALSE, FALSE), -- Not Confirmed
('unique_id_4', 'user4', 'user4@example.com',
 '$2b$12$AzesAG8eRtEH3cSQbl/VDer7y1h0/m9mjZP4XZa1Y7A9wq1J9HzF2',
 TRUE, TRUE); -- Deleted