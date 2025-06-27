// PmEditor.stories.tsx
import React from "react";
import type { Meta, StoryObj } from "@storybook/react";
import { PmEditor } from "./baseEditor";            


const meta: Meta<typeof PmEditor> = {
  title: "BaseUI/PmEditor",
  component: PmEditor,

  parameters: {
    layout: "fullscreen",
    backgrounds: {
      default: "canvas",
      values: [
        { name: "canvas", value: "#f3f4f6" },   
        { name: "dark",   value: "#1f2937" }   
      ]
    }
  },

  decorators: [
    (Story) => (
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          minHeight: "100vh",     
          padding: "0 20vw"
        }}
      >
        <Story />
      </div>
    )
  ]
};

export default meta;

type Story = StoryObj<typeof PmEditor>;

export const Playground: Story = {};
