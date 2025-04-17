import { Editor } from "@tiptap/react";
import { BoldIcon } from "src/ui/assets/icons/BoldIcon";
import { ItalicsIcon } from "src/ui/assets/icons/ItalicsIcon";
import { UnderlineIcon } from "src/ui/assets/icons/UnderlineIcon";
import { LinkIcon } from "src/ui/assets/icons/LinkIcon";
import { TextSelection } from "@tiptap/pm/state";
import { CancelIcon } from "src/ui/assets/icons/CancelIcon";
import clsx from "clsx";


export type SelectionMenuType = "link" | null;

export const SelectionMenu = ({
  editor,
  selectionType,
  setSelectionType,
}: {
  editor: Editor;
  selectionType: SelectionMenuType;
  setSelectionType: (type: SelectionMenuType) => void;
}) => {
  switch (selectionType) {
    case null:
      return (
        <>
          <button
            type="button"
            data-test-id="mark-bold"
            className={clsx({
              active: editor.isActive("bold"),
            })}
            onClick={() => editor.chain().toggleBold().run()}
          >
            <BoldIcon />
          </button>
          <button
            type="button"
            data-test-id="mark-italic"
            className={clsx({
              active: editor.isActive("italic"),
            })}
            onClick={() => editor.chain().toggleItalic().run()}
          >
            <ItalicsIcon />
          </button>
          <button
            type="button"
            data-test-id="mark-underline"
            className={clsx({
              active: editor.isActive("underline"),
            })}
            onClick={() => editor.chain().toggleUnderline().run()}
          >
            <UnderlineIcon />
          </button>
          <button
            type="button"
            data-test-id="mark-link"
            className={clsx({
              active: editor.isActive("link"),
            })}
            onClick={() => {
              setSelectionType("link");
            }}
          >
            <LinkIcon />
          </button>
        </>
      );
    case "link":
      return (
        <div className="insert-link-box">
          <input
            data-test-id="insert-link-value"
            autoFocus
            type="text"
            placeholder="Insert link address"
            onKeyDown={(event) => {
              if (event.key === "Enter") {
                editor
                  .chain()
                  .focus()
                  .setLink({
                    href: (event.target as HTMLInputElement).value,
                    target: "_blank",
                  })
                  .run();
                setSelectionType(null);
              }
            }}
          />
          <span
            data-test-id="cancel-link"
            onClick={() => editor.chain().focus().unsetLink().run()}
          >
            <CancelIcon />
          </span>
        </div>
      );
  }
};