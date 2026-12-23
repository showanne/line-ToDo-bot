MODULE_COLORS = {
    "header": "#2F5D50",
    "header_alt": "#415C7F",
    "primary": "#2C6E5F",
    "secondary": "#64748B",
    "danger": "#B45309",
    "text": "#1F2937",
    "muted": "#64748B",
    "separator": "#E5E7EB",
}


def create_module_header(title: str, background_color: str = MODULE_COLORS["header"]):
    return {
        "type": "box",
        "layout": "vertical",
        "backgroundColor": background_color,
        "paddingAll": "12px",
        "contents": [
            {
                "type": "text",
                "text": title,
                "weight": "bold",
                "size": "lg",
                "color": "#FFFFFF",
                "align": "center",
                "wrap": True,
            }
        ],
    }


def create_action_button(
    label: str,
    value: str,
    action_type: str = "message",
    style: str = "secondary",
    color: str = None,
):
    if action_type == "postback":
        action = {"type": "postback", "label": label, "data": value}
    elif action_type == "message":
        action = {"type": "message", "label": label, "text": value}
    else:
        raise ValueError(f"Unsupported Flex action type: {action_type}")

    button = {"type": "button", "action": action, "style": style}
    if color:
        button["color"] = color
    return button


def create_action_row(actions):
    return {
        "type": "box",
        "layout": "horizontal",
        "spacing": "sm",
        "contents": [
            create_action_button(
                label=action["label"],
                value=action["value"],
                action_type=action.get("type", "message"),
                style=action.get("style", "secondary"),
                color=action.get("color"),
            )
            for action in actions
        ],
    }


def create_navigation_footer(actions, columns: int = 2):
    rows = [
        actions[index:index + columns]
        for index in range(0, len(actions), columns)
    ]
    return {
        "type": "box",
        "layout": "vertical",
        "margin": "md",
        "contents": [{"type": "separator", "color": MODULE_COLORS["separator"], "margin": "sm"}]
        + [create_action_row(row) for row in rows],
    }


def create_module_bubble(
    title: str,
    body_contents,
    footer_contents=None,
    header_color: str = MODULE_COLORS["header"],
    size: str = "kilo",
):
    bubble = {
        "type": "bubble",
        "size": size,
        "header": create_module_header(title, header_color),
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": body_contents,
        },
    }
    if footer_contents:
        bubble["footer"] = {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": footer_contents,
        }
    return bubble


def create_module_carousel(bubbles):
    if not bubbles:
        raise ValueError("A Flex carousel requires at least one bubble.")
    if len(bubbles) == 1:
        return bubbles[0]
    return {"type": "carousel", "contents": bubbles}


def create_empty_state(title: str, message: str, action_label: str, action_text: str):
    return create_module_bubble(
        title,
        [
            {
                "type": "text",
                "text": message,
                "size": "sm",
                "color": MODULE_COLORS["muted"],
                "wrap": True,
            }
        ],
        footer_contents=[
            create_action_row(
                [{"label": action_label, "value": action_text, "style": "primary", "color": MODULE_COLORS["primary"]}]
            )
        ],
    )
