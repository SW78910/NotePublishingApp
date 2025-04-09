import { z } from "zod";

// Custom UUIDv4 validator using a refinement against a regular expression
export const uuid = z.string().refine(
  (value) =>
    /^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-4[0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$/.test(value),
  { message: "Not a valid UUIDv4." }
);

// Custom ISO 8601 datetime validator enforcing UTC timezone with the 'Z' syntax
export const datetime = z.string().refine(
  (value) =>
    /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(value),
  { message: "Invalid ISO 8601 datetime string." }
);

// Zod built-in email validator
export const email = z.string().email();
