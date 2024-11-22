-- Users
INSERT INTO "user" (id, uuid, name, email, password, confirmed, deleted)
VALUES
    (1, 'unique_id_1', 'user1', 'user1@example.com', 'hashed_password', TRUE, FALSE),
    (2, 'unique_id_2', 'user2', 'user2@example.com', 'hashed_password', TRUE, FALSE);

-- Sites
INSERT INTO "site" (uuid, user_id, version, children, private_url, public_url, properties)
VALUES
    -- Site for User 1
    ('site_uuid_1', 1, 0, ARRAY['space_uuid_1', 'space_uuid_2'], 'private_url_1', 'public_url_1', '{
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
    ('site_uuid_2', 2, 0, ARRAY['space_uuid_3'], 'private_url_2', 'public_url_2', '{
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
INSERT INTO "space" (uuid, user_id, version, parent_uuid, children, properties, active, deleted, deleted_at, deleted_by_parent)
VALUES
    -- Space for User 1
    ('space_uuid_1', 1, 0, 'site_uuid_1', ARRAY['page_uuid_1', 'page_uuid_2'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Space 1", "link": null},
          "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 24}
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "Bio for User 1s Space 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, TRUE, FALSE, NULL, FALSE),
    -- Deleted space for User 1
    ('space_uuid_2', 1, 1, 'site_uuid_1', ARRAY['page_uuid_3'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Space", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 24}
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "This is a deleted space", "link": null},
          "annotations": {"bold": true, "italics": true, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, FALSE, TRUE, '2024-10-03 12:00:00+00:00', FALSE),
    -- Space for User 2
    ('space_uuid_3', 2, 0, 'site_uuid_2', ARRAY['page_uuid_4'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 2s Space", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 24}
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 2s space bio", "link": null},
          "annotations": {"bold": false, "italics": true, "underline": true, "text_size": 12}
        }
      }
    }'::jsonb, TRUE, FALSE, NULL, FALSE);

-- Pages
INSERT INTO "page" (uuid, user_id, version, parent_uuid, children, properties, deleted, deleted_at, deleted_by_parent)
VALUES
    -- Pages for User 1 under Space 1
    ('page_uuid_1', 1, 0, 'space_uuid_1', ARRAY['card_uuid_1', 'card_uuid_2'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Page 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 20}
        }
      }
    }'::jsonb, FALSE, NULL, FALSE),
    ('page_uuid_2', 1, 1, 'space_uuid_1', ARRAY['card_uuid_3'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Page 2", "link": null},
          "annotations": {"bold": true, "italics": true, "underline": false, "text_size": 20}
        }
      }
    }'::jsonb, FALSE, NULL, FALSE),
    -- Deleted page under Deleted Space 2
    ('page_uuid_3', 1, 2, 'space_uuid_2', ARRAY['card_uuid_4', 'card_uuid_5'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Page", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 20}
        }
      }
    }'::jsonb, TRUE, '2024-10-03 12:00:00+00:00', TRUE),
    -- Page for User 2
    ('page_uuid_4', 2, 0, 'space_uuid_3', ARRAY[]::VARCHAR[], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 2s Page", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": true, "text_size": 20}
        }
      }
    }'::jsonb, FALSE, NULL, FALSE);

-- Cards
INSERT INTO "card" (uuid, user_id, version, parent_uuid, children, properties, width, height, x_position, y_position, deleted, deleted_at, deleted_by_parent)
VALUES
    -- Cards under Page 1
    ('card_uuid_1', 1, 0, 'page_uuid_1', ARRAY['block_uuid_1', 'block_uuid_2'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Card 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 18}
        }
      }
    }'::jsonb, 400, 300, 0, 0, FALSE, NULL, FALSE),
    ('card_uuid_2', 1, 0, 'page_uuid_1', ARRAY[]::VARCHAR[], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Card 2", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 18}
        }
      }
    }'::jsonb, 400, 300, 100, 100, FALSE, NULL, FALSE),
    -- Deleted Card under Page 2
    ('card_uuid_3', 1, 1, 'page_uuid_2', ARRAY['block_uuid_4'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Card 3", "link": null},
          "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 18}
        }
      }
    }'::jsonb, 500, 400, 50, 50, TRUE, '2024-10-01 12:00:00+00:00', FALSE),
    -- Deleted Cards under Deleted Page 3
    ('card_uuid_4', 1, 0, 'page_uuid_3', ARRAY[]::VARCHAR[], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Card 4", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 18}
        }
      }
    }'::jsonb, 400, 300, 0, 0, TRUE, '2024-10-03 12:00:00+00:00', TRUE),
    ('card_uuid_5', 1, 0, 'page_uuid_3', ARRAY['block_uuid_5'], '{
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Card 5", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": true, "text_size": 18}
        }
      }
    }'::jsonb, 400, 300, 100, 100, TRUE, '2024-10-02 12:00:00+00:00', FALSE);

-- Blocks
INSERT INTO "block" (uuid, user_id, version, parent_block_uuid, parent_card_uuid, properties, children, deleted, deleted_at, deleted_by_parent)
VALUES
    -- Blocks under Card 1
    ('block_uuid_1', 1, 0, NULL, 'card_uuid_1', '{
      "type": "paragraph",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Block 1", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], FALSE, NULL, FALSE),
    ('block_uuid_2', 1, 0, NULL, 'card_uuid_1', '{
      "type": "heading_1",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Heading Block", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 32}
        }
      }
    }'::jsonb, ARRAY['block_uuid_3'], FALSE, NULL, FALSE),
    -- Block under Block 2
    ('block_uuid_3', 1, 0, 'block_uuid_2', NULL, '{
      "type": "bulleted_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Bulleted Item", "link": null},
          "annotations": {"bold": true, "italics": false, "underline": false, "text_size": 16}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], FALSE, NULL, FALSE),
    -- Deleted Blocks under Deleted Card 3
    ('block_uuid_4', 1, 1, NULL, 'card_uuid_3', '{
      "type": "numbered_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Block 4", "link": null},
          "annotations": {"bold": false, "italics": false, "underline": false, "text_size": 12}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], TRUE, '2024-10-01 12:00:00+00:00', TRUE),
    -- Deleted Block under Deleted Card 5
    ('block_uuid_5', 1, 0, NULL, 'card_uuid_5', '{
      "type": "numbered_list",
      "properties": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {"content": "User 1s Deleted Block 5", "link": null},
          "annotations": {"bold": false, "italics": true, "underline": false, "text_size": 14}
        }
      }
    }'::jsonb, ARRAY[]::VARCHAR[], TRUE, '2024-10-02 12:00:00+00:00', TRUE);
