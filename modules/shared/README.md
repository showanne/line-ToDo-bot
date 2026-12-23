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

## Flex design contract

Use the helpers in `flex.py` for shared structural patterns:

- `create_module_header`: centered title, standard padding and color tokens
- `create_module_bubble`: common bubble body and optional footer layout
- `create_action_button` / `create_action_row`: consistent action placement
- `create_navigation_footer`: consistent separator and two-column navigation rows
- `create_empty_state`: empty-list message with an action
- `create_module_carousel`: consistent single-card or carousel wrapping

Modules may keep specialized content, fields, illustrations, and accent colors.
Do not duplicate the shared header, action, or empty-state structure.

## Dashboard contract

The Dashboard should provide one shared shell and module-owned content:

- Shared shell: module navigation, user selector, page title, loading/error/empty
  states, and common action feedback.
- Module content: summary, filters, list/table fields, and module-specific forms.
- Modules expose data only through their own registered API Blueprint.
- API list responses should include `status` and `items`; pagination metadata
  should use `page`, `page_size`, and `total` when pagination is implemented.
- Mutations should return a success status and resource identifier where useful.

The current Dashboard is Todo-specific. New modules should not add special cases
to its client code until the shared shell and module navigation are implemented.
