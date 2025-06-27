import { baseSchema } from "./schema";
import { EditorState } from "prosemirror-state"
import { keymap } from "prosemirror-keymap";
import { baseKeymap, toggleMark } from "prosemirror-commands";
import { history, undo, redo } from "prosemirror-history";
import { useMemo } from "react";

// Note - we need to make the below a use memot to return the initial state
// See chet examples - components/Basic.tsx - line 43
const initialDoc = baseSchema.node("doc", null, [
    baseSchema.node("paragraph", null, [
        baseSchema.text("Begin typing here...")
    ]),
]);

// Stuff we might do - 
// State is about doc, current selection, stored marks, plugins.
// We can change the selection/create a new selection
// We can apply transactions to the document
// Stored marks are the marks to be applied if you started typing
// Plugins are used to hook into state changes - they can fire when we press a given
// key, or make a transaction
// Can also store whatever you want in the state and have methods update it
export function useInitialEditorState() {
  return useMemo(() => {
    const doc = baseSchema.node("doc", null, [
      baseSchema.node("paragraph", null, [
        baseSchema.text("Begin typing here…")
      ])
    ]);

    return EditorState.create({
      schema:  baseSchema,
      doc,
      plugins: [
        history(),
        keymap({
          "Mod-z": undo,
          "Shift-Mod-z": redo,
          "Mod-b": toggleMark(baseSchema.marks.strong),
          "Mod-i": toggleMark(baseSchema.marks.em)
        }),
        keymap(baseKeymap)
      ]
    });
  }, []);           
}