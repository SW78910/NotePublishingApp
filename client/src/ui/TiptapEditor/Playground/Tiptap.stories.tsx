import type { Meta, StoryObj } from '@storybook/react';
import Editor from './Editor';

const meta: Meta<typeof Editor> = {
  title: 'Components/Editor',
  component: Editor,
  tags: ['autodocs'],
  decorators: [
    (Story) => (
      <div style={{ maxWidth: '800px', margin: '0 auto', border: '1px solid #ddd', padding: '1rem', borderRadius: '8px' }}>
        <Story />
      </div>
    ),
  ],
};

export default meta;

type Story = StoryObj<typeof Editor>;

export const Default: Story = {
  args: {},
};

export const EmptyContent: Story = {
  render: () => <Editor />,
};

export const WithInitialContent: Story = {
  render: () => (
    <Editor />
  ),
  parameters: {
    docs: {
      description: {
        story: 'This editor story initializes with the default content provided in the component.',
      },
    },
  },
};

export const NarrowContainer: Story = {
  decorators: [
    (Story) => (
      <div style={{ width: '300px', border: '1px solid #ddd', padding: '1rem', borderRadius: '8px' }}>
        <Story />
      </div>
    ),
  ],
  parameters: {
    docs: {
      description: {
        story: 'Editor rendered inside a narrow container to test responsiveness and text wrapping.',
      },
    },
  },
};
