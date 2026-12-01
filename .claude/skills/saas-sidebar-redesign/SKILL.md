---
name: saas-sidebar-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS-style interface with a fixed vertical navigation sidebar on the left (replacing the top nav bar), a consistent spacing/type/color token system, and a polished professional look. Use this skill whenever the user asks to modernize, restyle, polish, or "make it look like a real SaaS product", move navigation from the top to a left sidebar, add a side nav, introduce a design system or consistent spacing, or clean up the look of a Vue app, even if they never say "sidebar" or "SaaS".
---

# SaaS sidebar redesign for Vue 3

Turn an existing Vue 3 app into a modern SaaS-style interface: a left sidebar for navigation, a slim page header, and a shared set of design tokens so every view looks like it belongs to the same product. This is a visual and structural change only. Routes, data fetching, store logic, i18n keys, and component props stay as they are, because the user asked for a new look and silent behavior changes would be hard for them to spot in review.

## Principles

- **Tokens first, then components.** Inconsistent spacing comes from every view picking its own numbers. Define the scale once as CSS custom properties, then make views consume it. Otherwise the redesign is only a new nav on top of the old inconsistency.
- **Respect what exists.** Reuse the app's current palette, fonts, and rules (for example "no emojis", "custom SVG charts") rather than imposing a new brand. If the project has a CLAUDE.md or design-system notes, they override the defaults below.
- **Preserve behavior.** Keep every route reachable, keep `v-for` keys and i18n calls, keep modals working. Navigation labels must keep using the existing translation function, not hardcoded strings.
- **Small, reviewable diffs.** The shell and tokens go in first and are checked in the browser before touching individual views.

## Workflow

### 1. Discover (read-only)

Find out what you are working with before editing:

- Entry and shell: `src/App.vue`, `src/main.js|ts`, router setup (`vue-router`?). Locate the current top nav: the `<header>`, `<nav>`, and the `router-link` list.
- What else lives in the top bar: logo/title, language switcher, profile menu, notifications, global filters. Each needs a new home (see step 3).
- Existing styling approach: global CSS in App.vue, scoped styles per view, a UI library, Tailwind? Match it. With Tailwind, express tokens in the config instead of raw CSS variables.
- Existing colors, fonts, and any written design rules. Note hardcoded values that repeat (the same hex or padding in many files); those are the first migration targets.
- Whether the app uses `position: sticky`/`fixed` elements, modals, or dropdowns whose z-index or offsets assume a top bar.

Summarize findings to the user in a few lines before large edits.

### 2. Define design tokens

Put tokens in one place (typically `:root` in the global stylesheet or App.vue). Start from `references/tokens.md` and adapt the palette to the app's existing colors. The scale matters more than the exact values: a 4px spacing base, a short type scale, two or three radii, two or three shadows, and semantic colors (surface, border, text, muted text, accent, success/warning/danger/info).

### 3. Build the shell

Replace the top nav with this layout (see `references/layout.md` for markup and CSS to adapt):

- **Sidebar**, fixed, full height, about 240px wide. Top: logo/app name. Middle: nav links, optionally grouped under small muted section labels. Bottom: secondary controls that used to crowd the top bar (profile menu, language switcher).
- **Main column** to the right: a page header row (page title, optional actions) above a content area with a max width and consistent padding.
- **Active state** comes from `router-link-active` / `router-link-exact-active` (or the existing `:class` binding) with a clear background and accent, not just a color change.
- **Icons**: use inline SVG matching the app's style (stroke 1.5-2, 20px, `currentColor`). Follow the project's rule on emojis; when unsure, don't use them. Do not add an icon library dependency unless the user agrees.
- **Responsive**: below about 900px the sidebar becomes an off-canvas drawer opened from a menu button in the header, closing on route change and on Escape. Content gets full width.
- **Accessibility**: `<nav aria-label="Main">`, visible focus rings, `aria-current="page"` on the active link, buttons for the drawer toggle with `aria-expanded`.

Anything the old top bar offset (for example `margin-top` or `top: 64px` on sticky elements, `min-height: calc(100vh - header)`) must be updated, or content will sit under or beside the wrong thing.

### 4. Migrate views and components to the tokens

Work file by file, replacing hardcoded spacing, colors, radii, and shadows with tokens, and normalizing the common building blocks so they match across views: cards/panels, page and section headings, tables, buttons, form inputs and filter bars, badges/status pills, and modals. See `references/components.md` for the target look of each. Prefer fixing shared components first (filter bar, modals) because each fix propagates to every view.

Do not rewrite template logic, computed properties, or API calls. If a change does touch non-obvious logic (for example a layout calculation moved into JS), add a short comment explaining why.

### 5. Verify visually

Do not call the work done on a clean build alone, because layout bugs only show in the browser.

1. Make sure the dev server is running (use the project's own start skill or `npm run dev` / `pnpm dev`).
2. If Playwright MCP tools are available, use them: navigate to every route, take screenshots at desktop (about 1440px) and mobile (about 390px) widths, and check the console for errors. Otherwise ask the user to look and describe what they see.
3. Check: active link highlights correctly on each route, no content hidden behind the sidebar, no horizontal page scroll, modals and dropdowns still layer above the sidebar, drawer opens and closes on mobile.
4. Fix what you find, then report which routes you checked.

### 6. Report

Finish with a short summary: files changed, tokens introduced, where the old top-bar items moved, and anything deliberately left alone (for example views with heavy custom SVG charts that were only re-spaced). Mention follow-ups the user may want rather than doing them unasked.

## Project-specific notes

Check the repo's CLAUDE.md and agent definitions before starting. Typical rules worth honoring:

- If the project says `.vue` files must be created or significantly modified by a specific subagent (for example a `vue-expert` agent), delegate the view and component edits to it and give it the tokens and layout from steps 2 and 3.
- If the repo is public, don't commit local registry URLs, lockfiles the project ignores, or credentials while installing dependencies.
- Keep comments on non-obvious changes if the project asks for them.

## Common pitfalls

- Using `100vh` for the shell on mobile browsers; prefer `100dvh`.
- Putting `overflow: hidden` on the app root, which clips sticky headers and dropdowns.
- Forgetting that scoped view styles may set their own `max-width`, padding, or background that fight the new content area. Remove the duplicates rather than overriding them.
- Hardcoded nav labels. Keep `$t(...)` or the equivalent.
- Dark sidebar vs. light content: fine, but make sure text contrast stays at least 4.5:1.
