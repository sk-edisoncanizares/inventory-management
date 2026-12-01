# Target look for common building blocks

Apply these through the tokens so every view matches. Fix shared components first.

## Cards / panels
White surface, 1px `--color-border`, `--radius-md`, `--shadow-sm`, padding `--space-6`. Title row: `--text-lg` semibold, optional muted subtitle in `--text-sm`. No heavy borders or gradients.

## KPI / stat tiles
Label in `--text-xs` muted uppercase with slight letter spacing, value in `--text-2xl` semibold, optional delta pill below. Same height across a row (CSS grid with equal rows).

## Tables
No vertical borders. Header row: `--text-xs`, muted, uppercase, semibold, background `--color-bg`. Cells padded `--space-3` / `--space-4`, row separators 1px `--color-border`, subtle hover background. Numeric columns right-aligned. Wrap in a card with `overflow-x: auto`.

## Buttons
Primary: accent fill, white text. Secondary: white with border. Ghost: transparent, hover background. All share height (36px), `--radius-sm`, `--text-sm` medium, a visible `:focus-visible` ring, and a disabled style at reduced opacity.

## Inputs and filter bars
Height 36px, 1px border, `--radius-sm`, focus ring in accent. Labels above in `--text-xs` muted. Filter bars sit in a card or as a toolbar with `--space-3` gaps, wrapping on small screens.

## Badges / status pills
`--text-xs` medium, `--radius-sm` or fully rounded, tinted background (about 12% of the status color) with the status color as text. Meaning only: success, warning, danger, info, neutral.

## Modals
Backdrop `rgba(15, 23, 42, 0.5)` at `--z-modal`. Dialog: surface, `--radius-lg`, `--shadow-lg`, padding `--space-6`, max-width per content, header with title and close button, footer actions right-aligned. Must layer above the sidebar and its backdrop.

## Empty and loading states
Centered muted text with a short explanation, inside the same card the content would occupy, so the layout doesn't jump. Skeleton or simple "Loading..." text in muted color is fine; avoid layout shift.

## Charts
Keep the app's existing chart implementation. Only align their container to the card spec, use token colors for series where it doesn't change meaning, and make sure they shrink inside the narrower content area.
