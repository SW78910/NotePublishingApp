import * as t from "../helpers/dataHelpers/dataTypes"

export const UserSchema = t.object({
	id: t.number,
    version: t.number,
	name: t.string,
	uuid: t.uuid,
    email: t.email,
    confirmed: t.boolean,
    deleted: t.boolean
})

export type UserRecord = t.Infer<typeof UserSchema>

export const BlockSchema = new t.Validator({
    validate: (block: any) => {
        // Validate the structure first
        const baseValidation = t.object({
            uuid: t.uuid,
            version: t.number,
            user_id: t.number,
            parent_block_uuid: t.optional(t.uuid),
            parent_card_uuid: t.optional(t.uuid),
            children: t.array(t.string),
            deleted: t.boolean,
            deleted_at: t.optional(t.datetime),
            deleted_by_parent: t.boolean,
        }).validate(block);

        if (baseValidation) return baseValidation; // If base validation fails, return the error

        // Perform custom validation
        const { parent_block_uuid, parent_card_uuid } = block;
        if (!parent_block_uuid && !parent_card_uuid) {
            return { message: "Both parent_block_uuid and parent_card_uuid cannot be null.", path: [] };
        }
        if (parent_block_uuid && parent_card_uuid) {
            return { message: "Both parent_block_uuid and parent_card_uuid cannot be present at the same time.", path: [] };
        }

        return undefined; // No validation errors
    },
    inspect: () => "BlockSchema",
});

export type BlockRecord = t.Infer<typeof BlockSchema>;

export const CardSchema = t.object({
    uuid: t.uuid,
    version: t.number,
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
    version: t.number,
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
    version: t.number,
    user_id: t.number,
    parent_uuid: t.uuid,
    children: t.array(t.string),
    active: t.boolean,
    deleted: t.boolean,
    deleted_at: t.optional(t.datetime),
    deleted_by_parent: t.boolean,
});

export type SpaceRecord = t.Infer<typeof SpaceSchema>;

export const SiteSchema = t.object({
    uuid: t.uuid,
    version: t.number,
    user_id: t.number,
    children: t.array(t.string),
    private_url: t.string,
    public_url: t.string,
    deleted: t.optional(t.boolean), 
});

export type SiteRecord = t.Infer<typeof SiteSchema>;
