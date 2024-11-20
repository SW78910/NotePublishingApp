export type RootRoute = { type: "root" }
export type LoginRoute = { type: "login" }
export type ManageSite = { type: "manage-site" }
export type ManageSpaces = { type: "manage-spaces" }
export type EditSpace = { type: "edit-space"; spaceId: string; componentPath?: string}
export type UnknownRoute = { type: "unknown"; url: string }

export type Route =
	| RootRoute
	| LoginRoute
    | ManageSite
    | ManageSpaces
    | EditSpace
	| UnknownRoute

export function parseRoute(url: string): Route {
	const parsed = new URL(url)
	if (parsed.pathname === "/") return { type: "root" }
	if (parsed.pathname === "/login") return { type: "login" }
    if (parsed.pathname === "/manage-site") return { type: "manage-site" } 
    if (parsed.pathname === "/manage-spaces") return { type: "manage-spaces" }

    const params = matchRoutePath("/edit-space/:spaceId/*", parsed.pathname)
	if (params) {
		const componentPath = params["optionalPath"] || undefined
		return { type: "edit-space", spaceId: params.spaceId, componentPath }
	}

	return { type: "unknown", url }
}
export function formatRoute(route: Route) {
	if (route.type === "root") return "/"
	if (route.type === "login") return "/login"
    if (route.type === "manage-site") return "/manage-site"
    if (route.type === "manage-spaces") return "/manage-spaces"
    if (route.type === "edit-space") {
        if (route.componentPath) return `/edit-space/${route.spaceId}/${route.componentPath}`
        return `/edit-space/${route.spaceId}`
    }
}

type Params = { [key: string]: string }

function matchRoutePath(pattern: string, urlPath: string): Params | null {
	const patternSegments = pattern.split("/")
	const urlSegments = urlPath.split("/")

	if (patternSegments.length !== urlSegments.length) {
		return null
	}

	let params: Params = {}

	for (let i = 0; i < patternSegments.length; i++) {
		const patternSegment = patternSegments[i]
		const urlSegment = urlSegments[i]

		if (patternSegment === "*") {
			// Capture everything after the wildcard
			params["optionalPath"] = urlSegments.slice(i).join("/")
			break
		} else if (patternSegment.startsWith(":")) {
			const key = patternSegment.slice(1)
			params[key] = urlSegment
		} else if (patternSegment !== urlSegment) {
			return null
		}
	}

	return params
}
