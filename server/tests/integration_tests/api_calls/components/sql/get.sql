-- Assuming the users have been inserted as follows:
INSERT INTO "user" (id, uuid, name, email, password, confirmed, deleted)
VALUES
    (1, 'unique_id_1', 'user1', 'user1@example.com', 'hashed_password', TRUE, FALSE),
    (2, 'unique_id_2', 'user2', 'user2@example.com', 'hashed_password', TRUE, FALSE);

-- Sites
INSERT INTO "site" (uuid, user_id, children, private_url, public_url, properties)
VALUES
    -- Site for User 1
    ('site_uuid_1', 1, ARRAY['space_uuid_1', 'space_uuid_2', 'space_uuid_3'], 'private_url_1', 'public_url_1', '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Site", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 32}
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "Welcome to my site!", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb),
    -- Site for User 2
    ('site_uuid_2', 2, ARRAY['space_uuid_4'], 'private_url_2', 'public_url_2', '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 2s Site", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 32}
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "About User 2", "link": null},
          "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb);

-- Spaces
INSERT INTO "space" (uuid, user_id, children, properties, sub_url, deleted, deleted_at)
VALUES
    -- Spaces for User 1
    ('space_uuid_1', 1, ARRAY['page_uuid_1', 'page_uuid_2'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Space 1", "link": null},
        "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 24}
      }
    }'::jsonb, 'space1', FALSE, NULL),
    ('space_uuid_2', 1, ARRAY['page_uuid_3'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Space 2", "link": null},
        "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 24}
      }
    }'::jsonb, 'space2', FALSE, NULL),
    -- Deleted space for User 1
    ('space_uuid_3', 1, ARRAY['page_uuid_4'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Deleted Space", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 24}
      }
    }'::jsonb, 'space3', TRUE, '2024-10-02 12:00:00'),
    -- Space for User 2
    ('space_uuid_4', 2, ARRAY['page_uuid_5'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 2s Space", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 24}
      }
    }'::jsonb, 'space4', FALSE, NULL);

-- Pages
INSERT INTO "page" (uuid, user_id, children, properties, sub_url, deleted, deleted_at)
VALUES
    -- Pages for User 1
    ('page_uuid_1', 1, ARRAY['card_uuid_1', 'card_uuid_2'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Page 1", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 20}
      }
    }'::jsonb, 'page1', FALSE, NULL),
    ('page_uuid_2', 1, ARRAY['card_uuid_3'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Page 2", "link": null},
        "annotations": {"bold": true, "italics": true, "underline": false, "text_size": 20}
      }
    }'::jsonb, 'page2', FALSE, NULL),
    ('page_uuid_3', 1, ARRAY['card_uuid_4'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Page 3", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 20}
      }
    }'::jsonb, 'page3', FALSE, NULL),
    -- Deleted page for User 1
    ('page_uuid_4', 1, ARRAY[]::VARCHAR[], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Deleted Page", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 20}
      }
    }'::jsonb, 'page4', TRUE, '2024-10-01 12:00:00'),
    -- Pages for User 2
    ('page_uuid_5', 2, ARRAY[]::VARCHAR[], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 2s Page 1", "link": null},
        "annotations": {"bold": true, "italics": false, "underline": true, "text_size": 20}
      }
    }'::jsonb, 'page5', FALSE, NULL);

-- Cards
INSERT INTO "card" (uuid, user_id, children, properties, width, height, x_position, y_position, sub_url, deleted, deleted_at)
VALUES
    -- Cards for User 1
    ('card_uuid_1', 1, ARRAY['block_uuid_1', 'block_uuid_2'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Card 1", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 18}
      }
    }'::jsonb, 400, 300, 0, 0, 'card1', FALSE, NULL),
    ('card_uuid_2', 1, ARRAY[]::VARCHAR[], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Card 2", "link": null},
        "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 18}
      }
    }'::jsonb, 400, 300, 100, 100, 'card2', FALSE, NULL),
    -- Card 3 is deleted
    ('card_uuid_3', 1, ARRAY['block_uuid_3', 'block_uuid_4'], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Card 3", "link": null},
        "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 18}
      }
    }'::jsonb, 500, 400, 50, 50, 'card3', TRUE, '2024-10-04 12:00:00'),
    ('card_uuid_4', 1, ARRAY[]::VARCHAR[], '{
      "rich_text": {
        "rich_text_type": "text",
        "text": {"content": "User 1s Card 4", "link": null},
        "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 18}
      }
    }'::jsonb, 600, 500, 150, 150, 'card4', FALSE, NULL);

-- Blocks
INSERT INTO "block" (uuid, user_id, properties, children, deleted, deleted_at)
VALUES
    -- Blocks for User 1
    ('block_uuid_1', 1, '{
      "type": "paragraph",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Block 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], FALSE, NULL),

    ('block_uuid_2', 1, '{
      "type": "heading_1",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Heading Block", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 32}
        }
      }
    }'::jsonb, ARRAY['block_uuid_3']::VARCHAR[], FALSE, NULL),  -- block_uuid_3 added as a child

    -- Block 3 as a new block type 'bulleted_list'
    ('block_uuid_3', 1, '{
      "type": "bulleted_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Bulleted Item", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 16}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], FALSE, NULL),

    -- Block 4 deleted
    ('block_uuid_4', 1, '{
      "type": "numbered_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Numbered Item 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], TRUE, '2024-10-04 12:00:00'),

    -- Block 5 deleted
    ('block_uuid_5', 1, '{
      "type": "numbered_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Numbered Item 2", "link": null},
          "annotations": {"bold": true, "italics": true, "underline": true, "text_size": 12}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], TRUE, '2024-10-04 12:00:00');

