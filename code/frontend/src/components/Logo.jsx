/**
 * The Aperio logo: a door swung open on a spark of light ("aperio" is Latin for
 * "I open"). Drawn with a hard offset shadow to match the neo-brutalist theme.
 * Decorative by default, since it always sits next to the word "Aperio".
 * The favicon (public/favicon.svg) is a simplified version without the shadow.
 */
export default function Logo({ size = 32, title }) {
  const a11y = title ? { role: 'img', 'aria-label': title } : { 'aria-hidden': true }
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 64 64"
      width={size}
      height={size}
      style={{ display: 'block', flexShrink: 0 }}
      {...a11y}
    >
      <rect x="9" y="9" width="51" height="51" fill="#000" />
      <rect x="4" y="4" width="51" height="51" fill="#FFF6E5" stroke="#000" strokeWidth="4" />
      <rect x="13" y="12" width="22" height="36" fill="#000" />
      <path d="M24 21 L26 28 L33 30 L26 32 L24 39 L22 32 L15 30 L22 28 Z" fill="#FFD23F" />
      <path d="M35 12 L48 7 L48 53 L35 48 Z" fill="#FFD23F" stroke="#000" strokeWidth="3.5" strokeLinejoin="round" />
      <circle cx="44" cy="31" r="2" fill="#000" />
    </svg>
  )
}
