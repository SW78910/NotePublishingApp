import { BubbleMenu as BubbleMenuReact, Editor } from "@tiptap/react";
import { RefObject, useEffect, useState } from "react";
import { TextSelection } from "@tiptap/pm/state";
import { SelectionMenuType, SelectionMenu } from "./SelectionMenu";


export interface BubbleMenuProps {
  editor: Editor;
  containerRef: RefObject<HTMLDivElement>;
}


export const BubbleMenu = ({ editor, containerRef }: BubbleMenuProps) => {
  const [selectionType, setSelectionType] = useState<SelectionMenuType>(null);
  useEffect(() => {
    if (selectionType !== "link") setSelectionType(null);
  }, []);
  if (!editor || !containerRef.current) return null;
  return (
    <BubbleMenuReact
      pluginKey="bubbleMenu"
      editor={editor}
      className="bubble-menu"
      shouldShow={({ editor, view, state, oldState, from, to }) => {
        const { doc, selection } = state;
        const { empty } = selection;
        if (oldState?.selection !== state.selection) setSelectionType(null);
        function isTextSelection(value: unknown): value is TextSelection {
          return value instanceof TextSelection;
        }

        // Sometime check for `empty` is not enough.
        // Doubleclick an empty paragraph returns a node size of 2.
        // So we check also for an empty text size.
        const isEmptyTextBlock =
          !doc.textBetween(from, to).length && isTextSelection(state.selection);

        // When clicking on a element inside the bubble menu the editor "blur" event
        // is called and the bubble menu item is focussed. In this case we should
        // consider the menu as part of the editor and keep showing the menu
        const isChildOfMenu = view.dom.contains(document.activeElement);

        const hasEditorFocus = view.hasFocus() || isChildOfMenu;

        if (!hasEditorFocus || empty || isEmptyTextBlock) {
          return false;
        }

        return editor.isActive("paragraph");
      }}
      tippyOptions={{
        appendTo: containerRef.current,
      }}
    >
      <SelectionMenu
        editor={editor}
        selectionType={selectionType}
        setSelectionType={setSelectionType}
      />
    </BubbleMenuReact>
  );
};
