# Shared Module Experience

This package contains cross-module user-experience conventions and reusable
building blocks. Keep business-specific behavior inside each module.

## Command contract

Every module should define these command meanings where applicable:

| Meaning | Default aliases |
|---|---|
| Help | `help`, `幫助`, `說明`, `指令` |
| List | `list`, `清單`, `列表` |
| Add | `新增` |
| Cancel current flow | `取消` |

Modules can add localized aliases without changing the meaning. `matches_command`
normalizes whitespace and case for these exact command aliases; parameterized
commands such as `編輯 <ID>` remain module-owned.
Todo, Investment, Quote, Card, and Example handlers use this shared matcher for
their common help/list/cancel commands while retaining their domain aliases.

## Flex card design contract

Use the helpers in `flex.py` for shared structure; keep domain data and flows in
the owning module:

- A bubble has a contextual Header, a Body ordered by importance, and an optional
  Footer for primary actions or navigation.
- Use a centered, wrapped `lg` title with the shared 12px header padding. Use
  `create_module_bubble` rather than rebuilding the shell.
- Body content should wrap long values, separate primary data from metadata,
  and avoid relying on color alone to communicate state.
- Put the main action first. Keep action rows to at most two buttons; put
  contextual navigation after the actions, in a maximum two-column layout.
- Use the shared empty-state helper with a meaningful next step. Destructive
  actions must be visually distinct from ordinary navigation.
- Use `create_module_carousel` for both a single bubble and a carousel response.
- A module may set its own accent color. Status colors retain semantic meaning:
  Todo uses orange for pending, green for success/restore, blue for completed,
  and red for deleted/failed. Do not use a module accent to imply success or
  danger.

### List density and pagination

- Default record lists: up to 3 records per bubble, 9 content bubbles per
  response, then one next-page bubble. Advance the cursor by 9; do not silently
  truncate records.
- Compact indexes such as Todo tags/places may show up to 20 short entries per
  bubble, but still use the 9-content-plus-navigation response limit.
- Detail/action results may show up to 9 detail bubbles followed by one summary
  bubble indicating how many records were not expanded.
- A different density is acceptable for a specialized view only when the
  owning module documents the reason and pagination behavior.

### Button and spacing baseline

- Use `create_action_row` for operation buttons. Operation and navigation
  buttons share the same `sm` height and `sm` row gap; `create_navigation_footer`
  uses a two-column grid.
- Use `create_filter_chip` for interactive index/filter items and
  `create_tag_pill` for passive metadata labels. Filter chips are outlined and
  actionable; tag pills are quiet, fully rounded, and have no action.
- Keep shared card rhythm consistent: 12px header padding, `md` body spacing,
  `sm` footer/action-row spacing, and `md` navigation top margin. Local density
  changes should be confined to module-owned content, not shared navigation.
  Todo category management uses the shared operation buttons as the reference
  for compact update/add controls.
- The canonical token values are in [`../../DESIGN.md`](../../DESIGN.md), and
  the reusable implementations are in `modules/shared/flex.py`.

## Dashboard visual baseline

The project-wide visual tokens and Dashboard/Flex component rules are defined
in [`../../DESIGN.md`](../../DESIGN.md).

`static/dashboard-design-tokens.css` is the source of shared visual tokens:
canvas and surfaces, text and borders, spacing/radii, focus color, semantic
status colors, and module accents. Use `data-theme` to select a module accent;
keep status colors separate from that accent. `static/dashboard-modules.css`
provides the launcher and independent-module page primitives.

Every module dashboard should provide:

1. A page title, a way back to `/dashboard`, user selection, and its main
   module action where applicable.
2. A module-owned content area with clear hierarchy and responsive behavior.
3. Explicit loading, error, empty, and populated states. Show errors rather
   than rendering a success-shaped empty view.
4. Visible keyboard focus, readable contrast, and safe text rendering
   (`textContent` for API values).

Keep Todo's category sidebar, status tabs, card/table switch, filters, CRUD
modal, and 30-second refresh as its own feature set, not a required shell for
other modules. The Todo dashboard is the reference for a dense management
interface; smaller modules may use a simpler layout while reusing the same
tokens and state conventions.

## Dashboard contract

The Dashboard uses a platform launcher and independent module pages:

- `/dashboard` is the module launcher; each card links to one module dashboard.
- Todo remains at `/dashboard/todo`. Other modules own a separate page and theme.
- Reuse `static/dashboard-modules.css` and `static/dashboard-modules.js` for the
  common layout, user selector, loading/error/empty states, and safe text rendering.
- The shared user selector uses `/api/platform/users`, which collects identities
  from registered module tables.
- Module content and data access remain module-owned. Pages should use their
  module's registered API Blueprint, not another module's models.
- API list responses should include `status` and `items`; pagination metadata
  should use `page`, `page_size`, and `total` when pagination is implemented.
- Mutations should return a success status and resource identifier where useful.

The current Investment, Quote, Card, and Example dashboards are read-only views.
Their write workflows continue to use LINE commands or the existing REST APIs.
