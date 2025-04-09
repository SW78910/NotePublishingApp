import { z } from "zod";

// -----------------------
// User Schema
// -----------------------
export const UserSchema = z.object({
  id: z.number(),
  version: z.number(),
  name: z.string(),
  uuid: z.string().uuid(),
  email: z.string().email(),
  confirmed: z.boolean(),
  deleted: z.boolean(),
});

export type UserRecord = z.infer<typeof UserSchema>;

// -----------------------
// Block Schema
// -----------------------
const BlockBaseSchema = z.object({
  uuid: z.string().uuid(),
  version: z.number(),
  user_id: z.number(),
  parent_block_uuid: z.string().uuid().optional(),
  parent_card_uuid: z.string().uuid().optional(),
  children: z.array(z.string()),
  deleted: z.boolean(),
  deleted_at: z.date().optional(),
  deleted_by_parent: z.boolean(),
});

export const BlockSchema = BlockBaseSchema.superRefine((data, ctx) => {
  // Validate that exactly one of parent_block_uuid or parent_card_uuid is present.
  if (!data.parent_block_uuid && !data.parent_card_uuid) {
    ctx.addIssue({
      code: z.ZodIssueCode.custom,
      message: "Both parent_block_uuid and parent_card_uuid cannot be null.",
      path: [], // Specify a custom error at the object level
    });
  }
  if (data.parent_block_uuid && data.parent_card_uuid) {
    ctx.addIssue({
      code: z.ZodIssueCode.custom,
      message: "Both parent_block_uuid and parent_card_uuid cannot be present at the same time.",
      path: [],
    });
  }
});

export type BlockRecord = z.infer<typeof BlockSchema>;

// -----------------------
// Card Schema
// -----------------------
export const CardSchema = z.object({
  uuid: z.string().uuid(),
  version: z.number(),
  user_id: z.number(),
  parent_uuid: z.string().uuid(),
  children: z.array(z.string()),
  width: z.number(),
  height: z.number(),
  x_position: z.number(),
  y_position: z.number(),
  deleted: z.boolean(),
  deleted_at: z.date().optional(),
  deleted_by_parent: z.boolean(),
});

export type CardRecord = z.infer<typeof CardSchema>;

// -----------------------
// Page Schema
// -----------------------
export const PageSchema = z.object({
  uuid: z.string().uuid(),
  version: z.number(),
  user_id: z.number(),
  parent_uuid: z.string().uuid(),
  children: z.array(z.string()),
  deleted: z.boolean(),
  deleted_at: z.date().optional(),
  deleted_by_parent: z.boolean(),
});

export type PageRecord = z.infer<typeof PageSchema>;

// -----------------------
// Space Schema
// -----------------------
export const SpaceSchema = z.object({
  uuid: z.string().uuid(),
  version: z.number(),
  user_id: z.number(),
  parent_uuid: z.string().uuid(),
  children: z.array(z.string()),
  active: z.boolean(),
  deleted: z.boolean(),
  deleted_at: z.date().optional(),
  deleted_by_parent: z.boolean(),
});

export type SpaceRecord = z.infer<typeof SpaceSchema>;

// -----------------------
// Site Schema
// -----------------------
export const SiteSchema = z.object({
  uuid: z.string().uuid(),
  version: z.number(),
  user_id: z.number(),
  children: z.array(z.string()),
  private_url: z.string(),
  public_url: z.string(),
  // The original schema defined `deleted` as optional.
  deleted: z.boolean().optional(),
});

export type SiteRecord = z.infer<typeof SiteSchema>;
