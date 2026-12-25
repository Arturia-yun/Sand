import { createTheme } from '@mantine/core'

export const theme = createTheme({
  fontFamily: "system-ui, 'Microsoft YaHei', sans-serif",
  colors: {
    sand: [
      '#fff8e9', '#fff0d2', '#ffe5b7', '#ffda96', '#ffca71',
      '#fbb64e', '#e99c2c', '#c97b17', '#a55e11', '#874912',
    ],
  },
  primaryColor: 'sand',
  primaryShade: 3,
  autoContrast: true,
  defaultRadius: 'md',
  respectReducedMotion: true,
})
