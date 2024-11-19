// These custom errors should never contain sensitive information in the message.
// export class ValidationError extends Error {
// 	static statusCode = 400
// 	statusCode = 400
// }

export class AuthorisationError extends Error {
	static statusCode = 401
	statusCode = 401
}

export class NotFoundError extends Error {
	static statusCode = 404
	statusCode = 404
}

// export class TransactionConflictError extends Error {
// 	static statusCode = 409
// 	statusCode = 409
// }

/** The request failed due to failure of a previous request. */
// export class BrokenError extends Error {
// 	static statusCode = 424
// 	statusCode = 424
// }

// export class InternalServerError extends Error {
// 	static statusCode = 500
// 	statusCode = 500
// }