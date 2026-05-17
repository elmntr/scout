---
name: The Scout Design System
colors:
  surface: '#FFFFFF'
  surface-dim: '#dbdad5'
  surface-bright: '#fbf9f4'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f5f3ee'
  surface-container: '#f0eee9'
  surface-container-high: '#eae8e3'
  surface-container-highest: '#e4e2dd'
  on-surface: '#1b1c19'
  on-surface-variant: '#5b413a'
  inverse-surface: '#30312e'
  inverse-on-surface: '#f2f1ec'
  outline: '#8f7068'
  outline-variant: '#e3beb5'
  surface-tint: '#b22c00'
  primary: '#b22c00'
  on-primary: '#ffffff'
  primary-container: '#ff5c2e'
  on-primary-container: '#581100'
  inverse-primary: '#ffb5a1'
  secondary: '#615e59'
  on-secondary: '#ffffff'
  secondary-container: '#e5dfd8'
  on-secondary-container: '#66625d'
  tertiary: '#625e59'
  on-tertiary: '#ffffff'
  tertiary-container: '#98928d'
  on-tertiary-container: '#2f2b27'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffdbd1'
  primary-fixed-dim: '#ffb5a1'
  on-primary-fixed: '#3b0900'
  on-primary-fixed-variant: '#882000'
  secondary-fixed: '#e8e1db'
  secondary-fixed-dim: '#cbc6bf'
  on-secondary-fixed: '#1d1b17'
  on-secondary-fixed-variant: '#494641'
  tertiary-fixed: '#e8e1db'
  tertiary-fixed-dim: '#ccc5bf'
  on-tertiary-fixed: '#1e1b18'
  on-tertiary-fixed-variant: '#4a4642'
  background: '#fbf9f4'
  on-background: '#1b1c19'
  surface-variant: '#e4e2dd'
  surface-muted: '#F0EDE8'
  border: '#E4E0D8'
  border-muted: '#EDE9E3'
  text-muted: '#B0AAA3'
  text-ghost: '#CCC8C2'
  accent-hover: '#E84D20'
  accent-light: '#FFF0EB'
  accent-text: '#C73D18'
  positive: '#2D7A4A'
  warning: '#B87020'
  danger: '#C23B3B'
  cat-work: '#2A4A7A'
  cat-finance: '#2A6A4A'
  cat-social: '#5A3A7A'
  cat-promo: '#7A5020'
typography:
  display-lg:
    fontFamily: DM Sans
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: DM Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: DM Sans
    fontSize: 24px
    fontWeight: '500'
    lineHeight: 32px
  page-label:
    fontFamily: DM Sans
    fontSize: 11px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.1em
  body-main:
    fontFamily: DM Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-bold:
    fontFamily: DM Sans
    fontSize: 14px
    fontWeight: '700'
    lineHeight: 20px
  data-metric:
    fontFamily: DM Mono
    fontSize: 36px
    fontWeight: '500'
    lineHeight: 44px
  data-value:
    fontFamily: DM Mono
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 18px
  data-label:
    fontFamily: DM Mono
    fontSize: 11px
    fontWeight: '500'
    lineHeight: 16px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  sidebar-width: 240px
  content-max-width: 960px
  gutter: 24px
  stack-sm: 8px
  stack-md: 16px
  stack-lg: 32px
  margin-page: 40px
---

## Brand & Style
The design system for this personal email automation assistant is built on a "Digital Print" philosophy. It balances the efficiency of a high-performance tool with the tactile, warm soul of an editorial magazine. The personality is sharp and opinionated—Scout is a character, not just a utility.

The aesthetic avoids the sterile, "glassy" look of modern SaaS in favor of a **Warm Editorial** style. This is achieved through high-contrast typography, an aged paper color palette, and a strict adherence to flat, rectangular geometry. Every interaction should feel intentional and grounded, evoking the reliability of a well-organized physical desk.

**Key Principles:**
- **Irreverent Clarity:** Use bold, direct language and avoid corporate jargon.
- **Breathable Density:** Content is tightly packed in data areas but surrounded by generous, "paper" margins.
- **Analog Precision:** Focus on sharp 1px lines, monospaced data, and zero gradients.

## Colors
The palette is strictly light-mode, anchored by a warm `#F7F5F0` base that mimics aged paper. There are no cold blues or stark whites in the background layers.

**Usage Guidelines:**
- **Scout Orange:** Use sparingly for calls to action, active states, and Scout’s own interjections.
- **The Surface Hierarchy:** Background (`#F7F5F0`) is the foundation. Cards and panels use white (`#FFFFFF`) to pop forward. Input fields and subtle secondary sections use `#F0EDE8` to "sink" into the page.
- **Categorization:** Use the defined category colors for badges and labels only. Do not let these colors bleed into the global UI chrome.

## Typography
The typographic system creates a tension between the humanistic **DM Sans** (used for navigation and messaging) and the technical **DM Mono** (used for raw data and email metadata).

- **The Data Layer:** Email subjects, timestamps, and analytics must always use DM Mono. This signals that the information is "raw" or "captured."
- **The UI Layer:** All buttons, tooltips, and Scout’s "voice" (automated messages) use DM Sans.
- **Labels:** Use the `page-label` style for breadcrumbs and sidebar headers to reinforce the magazine aesthetic.

## Layout & Spacing
The layout is structured around a fixed 240px sidebar and a centered content column with a strict 960px ceiling. This prevents lines of text from becoming too long, maintaining readability.

**Layout Rules:**
- **Margins:** Large, 40px external margins give the content "breathing room" against the browser edge.
- **Grid:** Use a simple 12-column grid within the 960px container for dashboard layouts.
- **Alignment:** Elements should feel "snapped" to the grid. Use 1px dividers (`#E4E0D8`) to separate logical groups rather than using shadows or color blocks.

## Elevation & Depth
This design system avoids shadows entirely. Depth is communicated through **Tonal Layering** and **Line Work**.

- **Level 0 (Base):** `#F7F5F0` (The "Desk").
- **Level 1 (Surface):** `#FFFFFF` (The "Paper"). Use for main content cards. These should have a 1px border of `#E4E0D8`.
- **Level 2 (Active/Floating):** Use a slightly thicker 2px border or a solid `#1A1814` border for dropdowns or modals to make them "pop" without using shadows.
- **Dividers:** Use 1px solid lines to create internal hierarchy within a single surface.

## Shapes
The shape language is sharp and disciplined. To maintain the "analog/print" feel, rounded corners are kept to a minimum. 

- **Global Radius:** Use a maximum of 4px-6px for buttons and cards. 
- **Strict Caps:** Never exceed 6px. No pill-shaped buttons.
- **Inputs:** Square corners (0px) are preferred for text fields to emphasize the "form" aesthetic.

## Components
- **Buttons:** Rectangular with a 4px radius. Primary buttons use Scout Orange with white text. Secondary buttons use a 1px `#1A1814` border with no fill.
- **Input Fields:** Use `#F0EDE8` as a background fill with a 1px bottom-border only (`#E4E0D8`) to mimic a physical notepad. DM Mono for user input.
- **Chips/Badges:** Small, rectangular, with the specific category color as a subtle background and dark text. No icons unless strictly necessary.
- **Cards:** White background, 1px `#E4E0D8` border, no shadow. Headers within cards should be separated by a 1px horizontal rule.
- **Checkboxes:** Sharp 0px corners, 1px border. When checked, fill with `#1A1814`.
- **Sidebar Items:** High-contrast text. Active state indicated by a 2px vertical Scout Orange line on the left edge.
- **Empty States:** Use Scout's voice. "Nothing here but dust bunnies. Go take a walk." in DM Sans 14px.