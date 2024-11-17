import * as t from "../helpers/DataTypes"

export const UserSchema = t.object({
	id: t.number,
	name: t.string,
	uuid: t.uuid,
    email: t.email,
    confirmed: t.boolean,
    deleted: t.boolean
})

export type UserRecord = t.Infer<typeof UserSchema>

export const BlockSchema = t.object({
    uuid: t.uuid,
    user_id: t.number,
    parent_block_uuid: t.optional(t.uuid),
    parent_card_uuid: t.optional(t.uuid),
    children: t.array(t.string),
    deleted: t.boolean,
    deleted_at: t.optional(t.datetime),
    deleted_by_parent: t.boolean,
});

export type BlockRecord = t.Infer<typeof BlockSchema>;

export const CardSchema = t.object({
    uuid: t.uuid,
    user_id: t.number,
    parent_uuid: t.uuid,
    children: t.array(t.string),
    width: t.number,
    height: t.number,
    x_position: t.number,
    y_position: t.number,
    deleted: t.boolean,
    deleted_at: t.optional(t.datetime),
    deleted_by_parent: t.boolean,
});

export type CardRecord = t.Infer<typeof CardSchema>;

export const PageSchema = t.object({
    uuid: t.uuid,
    user_id: t.number,
    parent_uuid: t.uuid,
    children: t.array(t.string),
    deleted: t.boolean,
    deleted_at: t.optional(t.datetime),
    deleted_by_parent: t.boolean,
});

export type PageRecord = t.Infer<typeof PageSchema>;

export const SpaceSchema = t.object({
    uuid: t.uuid,
    user_id: t.number,
    parent_uuid: t.uuid,
    children: t.array(t.string),
    deleted: t.boolean,
    deleted_at: t.optional(t.datetime),
    deleted_by_parent: t.boolean,
});

export type SpaceRecord = t.Infer<typeof SpaceSchema>;

export const SiteSchema = t.object({
    uuid: t.uuid,
    user_id: t.number,
    children: t.array(t.string),
    private_url: t.string,
    public_url: t.string,
    deleted: t.optional(t.boolean), 
});

export type SiteRecord = t.Infer<typeof SiteSchema>;
