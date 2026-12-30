MODULE_COLORS = {
    "header": "#2F5D50",
    "header_alt": "#415C7F",
    "primary": "#2C6E5F",
    "secondary": "#64748B",
    "danger": "#B45309",
    "text": "#1F2937",
    "muted": "#64748B",
    "separator": "#E5E7EB",
    "todo_accent": "#E67E22",
    "quote_accent": "#7651A6",
    "success": "#27AE60",
    "warning": "#E67E22",
    "info": "#3498DB",
    "status_danger": "#E74C3C",
}

FLEX_LAYOUT = {
    "header_padding": "12px",
    "body_spacing": "md",
    "footer_spacing": "sm",
    "action_row_spacing": "sm",
    "navigation_margin": "md",
    "navigation_separator_margin": "sm",
    "button_height": "sm",
}


def create_module_header(
    title: str,
    background_color: str = MODULE_COLORS["header"],
    text_color: str = "#FFFFFF",
    text_size: str = "lg",
):
    return {
        "type": "box",
        "layout": "vertical",
        "backgroundColor": background_color,
        "paddingAll": FLEX_LAYOUT["header_padding"],
        "contents": [
            {
                "type": "text",
                "text": title,
                "weight": "bold",
                "size": text_size,
                "color": text_color,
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
    flex: int = 1,
):
    if action_type == "postback":
        action = {"type": "postback", "label": label, "data": value}
    elif action_type == "message":
        action = {"type": "message", "label": label, "text": value}
    else:
        raise ValueError(f"Unsupported Flex action type: {action_type}")

    button = {
        "type": "button",
        "action": action,
        "style": style,
        "height": FLEX_LAYOUT["button_height"],
        "flex": flex,
    }
    if color:
        button["color"] = color
    return button


def create_action_row(actions):
    return {
        "type": "box",
        "layout": "horizontal",
        "spacing": FLEX_LAYOUT["action_row_spacing"],
        "contents": [
            create_action_button(
                label=action["label"],
                value=action["value"],
                action_type=action.get("type", "message"),
                style=action.get("style", "secondary"),
                color=action.get("color"),
                flex=action.get("flex", 1),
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
        "margin": FLEX_LAYOUT["navigation_margin"],
        "contents": [
            {
                "type": "separator",
                "color": MODULE_COLORS["separator"],
                "margin": FLEX_LAYOUT["navigation_separator_margin"],
            }
        ]
        + [
            create_action_row(row)
            for row in rows
        ],
    }


def create_tag_pill(
    label: str,
    color: str = MODULE_COLORS["muted"],
    background_color: str = "#F1EFF5",
):
    return {
        "type": "box",
        "layout": "vertical",
        "backgroundColor": background_color,
        "cornerRadius": "full",
        "paddingStart": "8px",
        "paddingEnd": "8px",
        "paddingTop": "4px",
        "paddingBottom": "4px",
        "contents": [
            {
                "type": "text",
                "text": label,
                "color": color,
                "size": "xs",
                "wrap": False,
            }
        ],
    }


def create_filter_chip(
    label: str,
    value: str,
    action_label: str = None,
    color: str = MODULE_COLORS["primary"],
    flex: int = 1,
):
    return {
        "type": "box",
        "layout": "vertical",
        "flex": flex,
        "margin": "xs",
        "backgroundColor": "#F8FAFC",
        "borderColor": color,
        "borderWidth": "light",
        "cornerRadius": "md",
        "paddingAll": "8px",
        "action": {
            "type": "message",
            "label": action_label or label,
            "text": value,
        },
        "contents": [
            {
                "type": "text",
                "text": label,
                "size": "xs",
                "align": "center",
                "color": color,
                "weight": "bold",
                "wrap": True,
            }
        ],
    }


def create_module_bubble(
    title: str,
    body_contents,
    footer_contents=None,
    header_color: str = MODULE_COLORS["header"],
    size: str = "kilo",
    header_text_color: str = "#FFFFFF",
    header_text_size: str = "lg",
    body_spacing: str = None,
):
    bubble = {
        "type": "bubble",
        "size": size,
        "header": create_module_header(
            title,
            background_color=header_color,
            text_color=header_text_color,
            text_size=header_text_size,
        ),
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": body_spacing or FLEX_LAYOUT["body_spacing"],
            "contents": body_contents,
        },
    }
    if footer_contents:
        bubble["footer"] = {
            "type": "box",
            "layout": "vertical",
            "spacing": FLEX_LAYOUT["footer_spacing"],
            "contents": footer_contents,
        }
    return bubble


def create_module_carousel(bubbles):
    if not bubbles:
        raise ValueError("A Flex carousel requires at least one bubble.")
    if len(bubbles) == 1:
        return bubbles[0]
    return {"type": "carousel", "contents": bubbles}


def create_empty_state(
    title: str,
    message: str,
    action_label: str,
    action_text: str,
    header_color: str = MODULE_COLORS["header"],
    action_color: str = MODULE_COLORS["primary"],
):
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
                [{
                    "label": action_label,
                    "value": action_text,
                    "style": "primary",
                    "color": action_color,
                }]
            )
        ],
        header_color=header_color,
    )
