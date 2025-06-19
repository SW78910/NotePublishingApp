import {schema} from "prosemirror-schema-basic";
import {Schema, DOMParser} from "prosemirror-model";


// Note - toJSON() and fromJSON() are built in
const baseSchema = new Schema({
	nodes: {
		doc: {
			content: "block+",
			toDOM() { return ["article", { class: "pm-doc" }, 0]; },
			parseDOM: [
				{ tag: "article.pm-doc" },		// our own wrapper
				{ tag: "article" }				// generic fallback
			]
		},

		paragraph: {
			group: "block",
			content: "text*",
			marks: "_",
			toDOM() { return ["p", { class: "pm-paragraph" }, 0]; },
			parseDOM: [
				{ tag: "p.pm-paragraph" },
				{ tag: "p" }
			]
		},

		heading: {
			group: "block",
			content: "text*",
			marks: "",
			attrs: { level: { default: 1 } },

			// Clamp level to 1‒3 and emit <h1|h2|h3>
			toDOM(node) {
				const lvl = Math.min(3, Math.max(1, node.attrs.level));
				return [
					"h" + lvl,
					{ class: `pm-heading pm-heading-${lvl}` },
					0
				];
			},

			parseDOM: [
				{ tag: "h1", getAttrs() { return { level: 1 }; } },
				{ tag: "h2", getAttrs() { return { level: 2 }; } },
				{ tag: "h3", getAttrs() { return { level: 3 }; } }
			]
		},

		text: {
			inline: true,
			marks: "_",
			// A <span> wrapper isn’t strictly needed, but gives you
			// a styling hook if you ever want one.
			toDOM(node) { return ["span", { class: "pm-text" }, node.text]; },
			parseDOM: [
				{ tag: "span.pm-text" }	// treat our own styled span as plain text
			]
		}
	},

	marks: {
		strong: {
			toDOM() { return ["strong", { class: "pm-strong" }, 0]; },
			parseDOM: [
				{ tag: "strong.pm-strong" },
				{ tag: "strong" },
				{ tag: "b" },
				{ style: "font-weight=bold" }
			]
		},

		em: {
			toDOM() { return ["em", { class: "pm-em" }, 0]; },
			parseDOM: [
				{ tag: "em.pm-em" },
				{ tag: "em" },
				{ tag: "i" },
				{ style: "font-style=italic" }
			]
		}
	}
});
