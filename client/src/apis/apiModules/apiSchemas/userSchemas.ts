import * as z from "zod";


// Unified endpoint definition for each endpoint.
export const userEndpointSchemas = {
  confirmUser: {
    input: z.object({
      unique_id: z.string(),
    }),
    output: z.object({}),
  },
  createUser: {
    input: z.object({
      name: z.string(),
      email: z.string().email(),
      password: z.string(),
    }),
    output: z.object({
      name: z.string(),
      email: z.string().email(),
    }),
  },
  getIndividualUser: {
    input: z.null(),
    output: z.object({
      name: z.string(),
      email: z.string().email(),
    }),
  },
  hardDeleteUser: {
    input: z.null(),
    output: z.object({}),
  },
  loginUser: {
    input: z.object({
      email: z.string().email(),
      password: z.string(),
    }),
    output: z.object({
      jwt: z.string(),
      siteUuid: z.string().uuid(),
    }),
  },
  passwordReset: {
    input: z.object({
      unique_id: z.string(),
      password: z.string(),
    }),
    output: z.object({}),
  },
  passwordResetRequest: {
    input: z.object({
      email: z.string().email(),
    }),
    output: z.object({}),
  },
  refreshToken: {
    input: z.null(),
    output: z.object({
      new_jwt: z.string(),
    }),
  },
  softDeleteUser: {
    input: z.null(),
    output: z.object({
      id: z.number(),
      deleted: z.boolean(),
    }),
  },
  updateName: {
    input: z.object({
      new_name: z.string(),
    }),
    output: z.object({
      email: z.string().email(),
      name: z.string(),
    }),
  },
};

// Map endpoints to their input and output schemas
export type UserEndpointTypeMap = {
    [K in keyof typeof userEndpointSchemas]: [
      z.infer<typeof userEndpointSchemas[K]["input"]>,
      z.infer<typeof userEndpointSchemas[K]["output"]>
    ]
};
  
// Union of all endpoint names.
export type UserEndpointTypes = keyof typeof userEndpointSchemas;

// For a given endpoint, get its input type.
export type UserEndpointInputTypes<T extends UserEndpointTypes = UserEndpointTypes> = UserEndpointTypeMap[T][0];

// And similarly, its output type.
export type UserEndpointOutputTypes<T extends UserEndpointTypes = UserEndpointTypes> = UserEndpointTypeMap[T][1];
  