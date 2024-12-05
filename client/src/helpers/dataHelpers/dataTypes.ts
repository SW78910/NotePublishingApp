import * as t from "data-type-ts"
export * from "data-type-ts"
import * as emailValidator from "email-validator";

// Specifies uuid4 specifically
export const uuid = new t.Validator<string>({
	validate: (value) => {
		if (t.string.validate(value)) {
			return { message: `${JSON.stringify(value)} is not a string.` };
		}
		if (!value.match(/^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-4[0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$/)) {
			return { message: `${JSON.stringify(value)} is not a valid UUIDv4.` };
		}
		return undefined;
	},
	inspect: () => "UUIDv4",
});

// Specifies UTC timezone with the 'Z' syntax
export const datetime = new t.Validator<string>({
	validate: (value) =>
		t.string.validate(value) || !value.match(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{3})?Z$/)
			? { message: `${JSON.stringify(value)} is not a valid ISO 8601 datetime string.` }
			: undefined,
	inspect: () => "Datetime",
})

export const email = new t.Validator<string>({
	validate: (value) =>
		t.string.validate(value) || !emailValidator.validate(value)
			? { message: `${JSON.stringify(value)} is not a valid email address.` }
			: undefined,
	inspect: () => "Email",
});
