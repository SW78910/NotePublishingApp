import React, { HTMLAttributes } from 'react';


export interface IconProps extends HTMLAttributes<HTMLElement> {
  size?: number;
  color?: string;
}