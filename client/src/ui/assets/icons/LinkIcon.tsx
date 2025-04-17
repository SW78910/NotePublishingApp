import { CiLink } from "react-icons/ci";
import React from 'react';
import { IconProps } from './IconProps';


export const LinkIcon: React.FC<IconProps> = ({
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
      <CiLink size={size} color={color} />
    </i>
  );
};