DELETE FROM block;
DELETE FROM card;
DELETE FROM page;
DELETE FROM space;
DELETE FROM site;
DELETE FROM "user";


-- Reset sequences (indexes) for all tables
-- This is assuming all your sequences are named as tablename_id_seq. If not, adjust accordingly.
ALTER SEQUENCE block_id_seq RESTART WITH 1;
ALTER SEQUENCE card_id_seq RESTART WITH 1;
ALTER SEQUENCE page_id_seq RESTART WITH 1;
ALTER SEQUENCE space_id_seq RESTART WITH 1;
ALTER SEQUENCE site_id_seq RESTART WITH 1;
ALTER SEQUENCE user_id_seq RESTART WITH 1;

