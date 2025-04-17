import React, { useEffect } from 'react';
import { useEditor, EditorContent } from '@tiptap/react';
import CommandsExtension from './extensions/CommandsExtension';
import suggestion from './extensions/Suggestion';
import Heading from '@tiptap/extension-heading';
import Paragraph from '@tiptap/extension-paragraph';
import Document from '@tiptap/extension-document';
import Text from '@tiptap/extension-text';
import ListItem from '@tiptap/extension-list-item';
import OrderedList from '@tiptap/extension-ordered-list';
import BulletList from '@tiptap/extension-bullet-list';
import './Editor.css';

const Editor: React.FC = () => {
  const editor = useEditor({
    extensions: [
      Document,
      Paragraph,
      Text,
      Heading.configure({
        levels: [1, 2, 3],
      }),
      ListItem,
      BulletList,
      OrderedList,
      CommandsExtension.configure({ suggestion }),
    ],
    // content: `
    //   <p>Type a slash</p>
    //   <p></p>
    //   <p></p>
    // `,
  });

  useEffect(() => {
    return () => {
      editor?.destroy();
    };
  }, [editor]);

  if (!editor) return null;

  return (
    <EditorContent editor={editor} />
  );
};

export default Editor;
