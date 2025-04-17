import React from 'react';
import { CiImageOn } from "react-icons/ci";
import { IconProps } from './IconProps';


export const ImageIcon: React.FC<IconProps> = ({
  size = 16,
  color = 'black',
  style,
  ...htmlProps
}) => {
  // We spread all HTML props onto the wrapper <i>,
  // then render the actual <svg> inside via react‑icons.
  return (
    <i
      {...htmlProps}
      style={{ display: 'inline-flex', ...style }}
    >
      <CiImageOn size={size} color={color} />
    </i>
  );
};
