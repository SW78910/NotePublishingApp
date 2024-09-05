DELETE FROM block_model;
DELETE FROM card_model;
DELETE FROM page_model;
DELETE FROM site_model;


-- Reset sequences (indexes) for all tables
-- This is assuming all your sequences are named as tablename_id_seq. If not, adjust accordingly.
ALTER SEQUENCE block_model_id_seq RESTART WITH 1;
ALTER SEQUENCE card_model_id_seq RESTART WITH 1;
ALTER SEQUENCE page_model_id_seq RESTART WITH 1;
ALTER SEQUENCE site_model_id_seq RESTART WITH 1;

