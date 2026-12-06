import { createTheme } from '@mui/material'
import '@fontsource/space-grotesk/400.css'
import '@fontsource/space-grotesk/500.css'
import '@fontsource/space-grotesk/700.css'

/*
 * The app's only theme. Neo-brutalism: thick black outlines, hard offset shadows with no blur,
 * flat saturated colours, square corners, and buttons that press "into" their shadow.
 */

const INK = '#000000'
const YELLOW = '#FFD23F'
const CREAM = '#FFF6E5'
const BORDER = `3px solid ${INK}`
const shadow = (offset) => `${offset}px ${offset}px 0 ${INK}`

export default createTheme({
  palette: {
    mode: 'light',
    primary: { main: YELLOW, contrastText: INK },
    secondary: { main: '#FF6B9D', contrastText: INK },
    info: { main: '#4DD4FF', contrastText: INK },
    success: { main: '#7AE582', contrastText: INK },
    warning: { main: '#FF9F1C', contrastText: INK },
    error: { main: '#FF5C5C', contrastText: INK },
    background: { default: CREAM, paper: '#FFFFFF' },
    text: { primary: INK, secondary: '#333333' },
    divider: INK,
  },
  shape: { borderRadius: 0 },
  typography: {
    fontFamily: '"Space Grotesk", system-ui, sans-serif',
    h4: { fontWeight: 700, letterSpacing: '-0.02em' },
    h5: { fontWeight: 700 },
    h6: { fontWeight: 700 },
    button: { fontWeight: 700, letterSpacing: '0.04em' },
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          // Dotted "paper" background
          backgroundImage: 'radial-gradient(rgba(0,0,0,0.12) 1px, transparent 1px)',
          backgroundSize: '22px 22px',
        },
      },
    },
    MuiButtonBase: {
      defaultProps: { disableRipple: true },
      styleOverrides: {
        // Ripples are off, so make keyboard focus obvious instead
        root: { '&.Mui-focusVisible': { outline: BORDER, outlineOffset: 2 } },
      },
    },
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: { transition: 'transform 80ms ease, box-shadow 80ms ease' },
        contained: {
          border: BORDER,
          boxShadow: shadow(4),
          '&:hover': { boxShadow: shadow(6), transform: 'translate(-2px, -2px)' },
          '&:active': { boxShadow: 'none', transform: 'translate(4px, 4px)' },
          '&.Mui-disabled': { border: BORDER, boxShadow: 'none' },
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: { backgroundImage: 'none' },
        outlined: { border: BORDER },
        elevation: { border: BORDER, boxShadow: shadow(6) },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: { border: 'none', borderBottom: BORDER, boxShadow: 'none' },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: { backgroundColor: CREAM, border: 'none', borderRight: BORDER, boxShadow: 'none' },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          boxShadow: shadow(6),
          transition: 'transform 100ms ease, box-shadow 100ms ease',
          '&:hover': { transform: 'translate(-3px, -3px)', boxShadow: shadow(9) },
        },
      },
    },
    MuiCardActionArea: {
      styleOverrides: { focusHighlight: { display: 'none' } },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: '#FFFFFF',
          '& .MuiOutlinedInput-notchedOutline': { border: BORDER },
          '&:hover .MuiOutlinedInput-notchedOutline': { borderColor: INK },
          '&.Mui-focused .MuiOutlinedInput-notchedOutline': { border: BORDER },
          '&.Mui-focused': { boxShadow: shadow(4) },
        },
      },
    },
    MuiInputLabel: {
      styleOverrides: {
        root: { color: INK, fontWeight: 500, '&.Mui-focused': { color: INK } },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: { border: `2px solid ${INK}`, borderRadius: 0, fontWeight: 700, backgroundColor: '#C4B5FD' },
        outlined: { backgroundColor: 'transparent' },
      },
    },
    MuiAlert: {
      styleOverrides: {
        root: { border: BORDER, boxShadow: shadow(4), color: INK, fontWeight: 500 },
      },
    },
    MuiListItemButton: {
      styleOverrides: {
        root: {
          margin: '2px 10px',
          border: '2px solid transparent',
          '&:hover': { backgroundColor: 'rgba(0,0,0,0.06)', borderColor: INK },
          '&.Mui-selected, &.Mui-selected:hover': {
            backgroundColor: YELLOW,
            border: `2px solid ${INK}`,
            boxShadow: shadow(3),
          },
        },
      },
    },
    MuiSvgIcon: {
      // Yellow icons on white are too faint, so "primary" icons are drawn in ink
      styleOverrides: { colorPrimary: { color: INK } },
    },
    MuiListItemIcon: {
      styleOverrides: { root: { color: INK, minWidth: 40 } },
    },
    MuiListItemText: {
      styleOverrides: { primary: { fontWeight: 500 } },
    },
    MuiListSubheader: {
      styleOverrides: {
        root: {
          backgroundColor: 'transparent',
          color: INK,
          fontWeight: 700,
          textTransform: 'uppercase',
          letterSpacing: '0.08em',
          lineHeight: '36px',
          marginTop: 8,
        },
      },
    },
    MuiMenuItem: {
      styleOverrides: {
        root: { '&.Mui-selected, &.Mui-selected:hover': { backgroundColor: YELLOW } },
      },
    },
    MuiTooltip: {
      styleOverrides: {
        tooltip: { backgroundColor: INK, borderRadius: 0, fontWeight: 700 },
      },
    },
  },
})
