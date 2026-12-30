# modules/todo/flex_templates.py
import re
from linebot.v3.messaging.models import QuickReply, QuickReplyItem, MessageAction
from modules.shared.flex import (
    MODULE_COLORS,
    create_action_button,
    create_action_row,
    create_empty_state,
    create_filter_chip,
    create_module_bubble,
    create_module_carousel,
    create_navigation_footer,
)

def extract_metadata(text):
    """
    從訊息字串中提取標籤（#）與地點（@）
    返回：標籤列表, 地點, 移除標籤與地點後的原始文字
    """
    tags = re.findall(r'#([^\s#@]+)', text)
    place_match = re.search(r'@([^\s#@]+)', text)
    place = place_match.group(1) if place_match else None

    clean_text = re.sub(r'#[^\s#@]+', '', text)
    clean_text = re.sub(r'@[^\s#@]+', '', clean_text).strip()
    return tags, place, clean_text

def get_quick_reply(options):
    """
    生成 LINE Quick Reply 選項按鈕。
    """
    if not options: return None
    items = []
    for opt in options:
        if isinstance(opt, tuple):
            label, text = opt
        else:
            label = text = opt
        items.append(QuickReplyItem(action=MessageAction(label=label[:20], text=text)))
    return QuickReply(items=items)

def create_context_navigation_footer(context_type, target_val=None):
    """
    根據當前情境生成 2x2 四格智慧導覽列。
    """
    def btn(label, text):
        return {"label": label, "value": text, "style": "link"}

    row1 = []; row2 = []

    if context_type == "main":
        row1 = [btn("⬅️ 首頁", "help"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增分類", "新增"), btn("📜 全部", "list")]

    elif context_type == "category":
        cat = target_val
        row1 = [btn("⬅️ 主分類", "cat"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增子分類", f"新增 {cat}"), btn("📜 全部", f"list {cat}")]

    elif context_type == "subcategory":
        path = target_val
        main_cat = path.split("/")[0] if "/" in path else path
        row1 = [btn("⬅️ 上一層", f"list {main_cat}"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增至此", f"新增 {path}"), btn("🔄 排序", f"list {path}")]

    elif context_type in ["success", "deleted"]:
        path = target_val or ""
        row1 = [btn("⬅️ 返回清單", f"list {path}" if path else "list"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 再新增", f"新增 {path}" if path else "新增"), btn("📜 查看清單", f"list {path}" if path else "list")]

    elif context_type == "search":
        val = target_val or ""
        search_type = "tags" if val.startswith("#") else "places"
        row1 = [btn("⬅️ 搜尋", search_type), btn("🔍 探索", "help")]
        row2 = [btn("🔁 重新搜尋", val), btn("📜 查看清單", f"list {val}")]

    elif context_type == "mgmt_cat":
        row1 = [btn("⬅️ 返回", "help"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增分類", "新增"), btn("📜 查看清單", "list")]

    elif context_type == "mgmt_subcat":
        cat = target_val or ""
        row1 = [btn("⬅️ 返回", "cat"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增子分類", f"新增 {cat}" if cat else "新增"), btn("📜 查看清單", f"list {cat}" if cat else "list")]

    elif context_type == "help":
        row1 = [btn("📝 待辦", "@待辦"), btn("📈 投資", "@投資")]
        row2 = [btn("💬 佳句", "@佳句"), btn("👔 名片", "@名片")]

    else:
        row1 = [btn("⬅️ 首頁", "help"), btn("🔍 探索", "help")]
        row2 = [btn("➕ 新增項目", "新增"), btn("📜 全部清單", "list")]

    return create_navigation_footer(row1 + row2)


def _create_out_of_range_page(title, command):
    return create_module_bubble(
        title,
        [{"type": "text", "text": "這一頁沒有資料，請回到第一頁重新瀏覽。", "size": "sm", "wrap": True}],
        footer_contents=[
            create_action_row([{
                "label": "回到第一頁",
                "value": f"{command} @0",
                "style": "primary",
                "color": MODULE_COLORS["todo_accent"],
            }])
        ],
        header_color=MODULE_COLORS["todo_accent"],
        size="mega",
    )


def create_todo_flex_message(items, group_by_sub_category=False, offset=0, base_command="list", compact=False, header_title=None, context_info=None):
    if not items:
        return create_empty_state(
            "待辦清單",
            "目前沒有可顯示的待辦事項。",
            "新增事項",
            "新增",
            header_color=MODULE_COLORS["todo_accent"],
            action_color=MODULE_COLORS["todo_accent"],
        )

    groups = {}
    for i in items:
        if group_by_sub_category:
            sub_cat_str = i[7]
            sub_cat_list = [s.strip() for s in sub_cat_str.split(",")] if sub_cat_str else ["未分類"]
            for sc in sub_cat_list:
                if sc not in groups: groups[sc] = []
                groups[sc].append(i)
        else:
            cat_name = str(i[6]) if i[6] else "未分類"
            if cat_name not in groups: groups[cat_name] = []
            groups[cat_name].append(i)

    bubble_specs = []
    for group_name, group_items in groups.items():
        sorted_items = sorted(group_items, key=lambda x: x[0], reverse=True)
        chunks = [sorted_items[x:x+3] for x in range(0, len(sorted_items), 3)]

        if compact:
            bubble_specs.append({
                "name": group_name, "items": chunks[0],
                "show_more": len(sorted_items) > 3, "total_count": len(sorted_items)
            })
        else:
            for idx, chunk in enumerate(chunks):
                label = f"{group_name} ({idx+1}/{len(chunks)})" if len(chunks) > 1 else group_name
                bubble_specs.append({"name": label, "items": chunk, "show_more": False})

    total_bubbles = len(bubble_specs)
    page_size = 9
    display_specs = bubble_specs[offset:offset + page_size]
    has_next = total_bubbles > offset + page_size
    next_offset = offset + page_size

    if not display_specs:
        return _create_out_of_range_page("待辦清單", base_command)

    bubbles = []
    for spec in display_specs:
        contents = []
        curr_ctx = "main"; curr_val = None

        if compact and spec.get("name"):
            if context_info and context_info.get("type") == "category":
                curr_ctx = "subcategory"; curr_val = f"{context_info['val']}/{spec['name']}"
            else:
                curr_ctx = "category"; curr_val = spec["name"]
        elif context_info:
            c_type = context_info.get("type")
            if c_type == "subcategory":
                curr_ctx = "subcategory"; curr_val = header_title if header_title and "/" in header_title else context_info.get("val")
            elif c_type in ["tag", "place"]:
                curr_ctx = "search"; curr_val = f"#{context_info['val']}" if c_type == "tag" else f"@{context_info['val']}"
            else:
                curr_ctx = c_type; curr_val = context_info.get("val")

        bubble_footer = create_context_navigation_footer(curr_ctx, curr_val)

        for idx, item in enumerate(spec["items"]):
            item_id, title, _, is_done, place, _, _, sub_cats, tags = item

            item_box = {"type": "box", "layout": "vertical", "spacing": "sm", "contents": [
                {"type": "box", "layout": "horizontal", "contents": [
                    {"type": "text", "text": f"#{item_id}", "size": "xs", "color": "#aaaaaa", "flex": 0},
                    {"type": "text", "text": title, "weight": "bold", "size": "md", "flex": 1, "margin": "md", "wrap": True}
                ]}
            ]}

            details = []
            if tags: details.append({"type": "text", "text": "#" + str(tags).replace(", ", " #"), "size": "xs", "color": "#1db446", "wrap": True})
            info = f"子分類: {sub_cats or '無'}" if not group_by_sub_category else f"主分類: {item[6] or '無'}"
            if place: info += f" | 地點: {place}"
            details.append({"type": "text", "text": info, "size": "xxs", "color": "#999999", "wrap": True})
            item_box["contents"].append({"type": "box", "layout": "vertical", "margin": "sm", "contents": details})

            actions = []
            if not is_done:
                actions.append({
                    "label": "完成",
                    "value": f"完成 {item_id}",
                    "style": "primary",
                    "color": MODULE_COLORS["todo_accent"],
                })
            actions.append({
                "label": "刪除",
                "value": f"刪除 {item_id}",
                "style": "secondary",
                "color": MODULE_COLORS["status_danger"],
            })
            action_row = create_action_row(actions)
            action_row["margin"] = "md"
            item_box["contents"].append(action_row)

            contents.append(item_box)
            if idx < len(spec["items"]) - 1:
                contents.append({"type": "separator", "margin": "lg", "color": "#F5F5F5"})

        if compact and spec.get("show_more"):
            target_cmd = f"list {spec['name']}" if not group_by_sub_category else f"list {header_title}/{spec['name']}"
            contents.append({"type": "separator", "margin": "xl", "color": "#F5F5F5"})
            contents.append(
                create_action_button(
                    label=f"查看全部 ({spec['total_count']})",
                    value=target_cmd,
                    style="link",
                    color="#8D6E63",
                )
            )

        bubbles.append(
            create_module_bubble(
                spec["name"],
                contents,
                footer_contents=[bubble_footer],
                header_color=MODULE_COLORS["todo_accent"],
                size="mega",
            )
        )

    if has_next:
        bubbles.append(
            create_module_bubble(
                "下一頁",
                [{"type": "text", "text": "還有更多待辦事項，請前往下一頁。", "size": "sm", "wrap": True}],
                footer_contents=[
                    create_action_row([{
                        "label": "下一頁",
                        "value": f"{base_command} @{next_offset}",
                        "style": "primary",
                        "color": MODULE_COLORS["todo_accent"],
                    }])
                ],
                header_color=MODULE_COLORS["todo_accent"],
                size="mega",
            )
        )

    return create_module_carousel(bubbles)

def create_item_detail_carousel(items, context_info=None, is_new=False, is_fail=False, is_deleted=False):
    if not items and not is_fail: return None
    bubbles = []

    ctx_type = "success" if (is_new or not is_deleted) else "deleted"
    if is_fail: ctx_type = "main"

    target_path = None
    if context_info:
        target_path = context_info.get("val")
    elif items:
        cat = items[0][6]; sub = items[0][7]
        target_path = f"{cat}/{sub}" if sub else cat

    bubble_footer = create_context_navigation_footer(ctx_type, target_path)

    if is_fail:
        bubbles.append(
            create_module_bubble(
                "操作失敗",
                [{"type": "text", "text": "請檢查輸入格式或重試。", "align": "center", "size": "sm", "wrap": True}],
                footer_contents=[bubble_footer],
                header_color=MODULE_COLORS["status_danger"],
                size="mega",
            )
        )
    else:
        display_items = items[:9]
        has_more = len(items) > 9

        for item in display_items:
            item_id, title, _, is_done, place, _, cat_name, sub_cats, tags = item

            if is_deleted:
                bg_color = MODULE_COLORS["status_danger"]
                status_label = "🗑️ 事項已刪除"
            elif is_new:
                bg_color = MODULE_COLORS["success"]
                status_label = f"{cat_name} / {sub_cats}" if sub_cats else cat_name
            elif is_done:
                bg_color = MODULE_COLORS["info"]
                status_label = f"{cat_name} / {sub_cats}" if sub_cats else cat_name
            else:
                bg_color = MODULE_COLORS["warning"]
                status_label = f"{cat_name} / {sub_cats}" if sub_cats else cat_name

            body_contents = [
                {"type": "box", "layout": "horizontal", "contents": [
                    {"type": "text", "text": f"#{item_id}", "size": "xs", "color": "#aaaaaa", "flex": 0},
                    {"type": "text", "text": title, "weight": "bold", "size": "lg", "flex": 1, "margin": "md", "wrap": True}
                ]}
            ]

            if tags:
                body_contents.append({"type": "text", "text": "#" + str(tags).replace(", ", " #"), "size": "sm", "color": "#1db446", "wrap": True, "margin": "md"})
            if place:
                body_contents.append({"type": "box", "layout": "horizontal", "margin": "md", "contents": [
                    {"type": "text", "text": "📍", "size": "sm", "flex": 0},
                    {"type": "text", "text": f"地點: {place}", "size": "sm", "color": "#666666", "flex": 1, "margin": "sm", "wrap": True}
                ]})

            if not is_deleted:
                btn_contents = []
                if not is_done:
                    btn_contents.append(create_action_row([{
                        "label": "✅ 標記完成",
                        "value": f"完成 {item_id}",
                        "style": "primary",
                        "color": MODULE_COLORS["todo_accent"],
                    }]))

                btn_contents.append(create_action_row([
                    {
                        "label": "✏️ 編輯",
                        "value": f"編輯 {item_id}",
                        "style": "secondary",
                    },
                    {
                        "label": "🗑️ 刪除",
                        "value": f"刪除 {item_id}",
                        "style": "secondary",
                        "color": MODULE_COLORS["status_danger"],
                    },
                ]))
                body_contents.append({"type": "box", "layout": "vertical", "margin": "xl", "spacing": "sm", "contents": btn_contents})
            else:
                body_contents.append(create_action_row([{
                    "label": "復原事項",
                    "value": f"復原 {item_id}",
                    "style": "primary",
                    "color": MODULE_COLORS["success"],
                }]))

            bubbles.append(
                create_module_bubble(
                    status_label,
                    body_contents,
                    footer_contents=[bubble_footer],
                    header_color=bg_color,
                    size="mega",
                )
            )

        if has_more:
            bubbles.append(
                create_module_bubble(
                    "還有更多事項",
                    [
                        {"type": "text", "text": f"其餘 {len(items) - 9} 筆未逐張顯示。", "weight": "bold", "size": "md", "align": "center", "wrap": True},
                        {"type": "text", "text": "操作結果已同步完成。", "size": "xs", "color": MODULE_COLORS["muted"], "align": "center", "wrap": True},
                    ],
                    footer_contents=[bubble_footer],
                    header_color=MODULE_COLORS["todo_accent"],
                    size="mega",
                )
            )
    return create_module_carousel(bubbles)

def create_category_management_flex(grouped_data, is_sub=False, offset=0, base_command="categories"):
    bubble_specs = []
    if is_sub:
        for main_cat, subs in grouped_data.items():
            chunks = [subs[x:x+3] for x in range(0, len(subs), 3)]
            for idx, chunk in enumerate(chunks):
                label = f"{main_cat} ({idx+1}/{len(chunks)})" if len(chunks) > 1 else main_cat
                bubble_specs.append({"type": "sub", "header": label, "main": main_cat, "items": chunk})
    else:
        main_cats = list(grouped_data.items())
        chunks = [main_cats[x:x+4] for x in range(0, len(main_cats), 4)]
        for idx, chunk in enumerate(chunks):
            label = f"主分類管理 ({idx+1}/{len(chunks)})" if len(chunks) > 1 else "主分類管理"
            bubble_specs.append({"type": "main", "header": label, "items": chunk})

    page_size = 9
    total_bubbles = len(bubble_specs)
    display_specs = bubble_specs[offset:offset + page_size]
    has_next = total_bubbles > offset + page_size
    next_offset = offset + page_size

    if not bubble_specs:
        title = "子分類管理" if is_sub else "主分類管理"
        message = "目前沒有可顯示的分類資料。"
        return create_empty_state(
            title,
            message,
            "新增分類",
            "新增",
            header_color=MODULE_COLORS["todo_accent"],
            action_color=MODULE_COLORS["todo_accent"],
        )
    if not display_specs:
        return _create_out_of_range_page("分類管理", base_command)

    bubbles = []
    for spec in display_specs:
        contents = []
        bubble_footer = create_context_navigation_footer("mgmt_cat")
        if spec["type"] == "sub":
            for idx, item in enumerate(spec["items"]):
                sub, count = item; path = f"{spec['main']}/{sub}"; display_name = f"{sub} ({count})" if count > 0 else sub
                row = {
                    "type": "box",
                    "layout": "horizontal",
                    "spacing": "sm",
                    "alignItems": "center",
                    "contents": [
                        {
                            "type": "text",
                            "text": display_name,
                            "weight": "bold",
                            "size": "sm",
                            "color": "#424242",
                            "flex": 4,
                            "action": {
                                "type": "message",
                                "label": sub,
                                "text": f"list {path}",
                            },
                        },
                        create_action_button(
                            "改名",
                            f"rename_sub {path} -> ",
                            style="secondary",
                            flex=2,
                        ),
                        create_action_button(
                            "新增",
                            f"新增 {path}",
                            style="primary",
                            color=MODULE_COLORS["todo_accent"],
                            flex=2,
                        ),
                    ],
                }
                contents.append(row)
                if idx < len(spec["items"]) - 1: contents.append({"type": "separator", "margin": "sm", "color": "#F5F5F5"})
            bubble_footer = create_context_navigation_footer("mgmt_subcat", spec["main"])
        else:
            for idx, item in enumerate(spec["items"]):
                m, count = item; display_name = f"{m} ({count})" if count > 0 else m
                row = {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "xs",
                    "contents": [
                        {
                            "type": "box",
                            "layout": "horizontal",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": display_name,
                                    "weight": "bold",
                                    "size": "md",
                                    "color": "#5D4037",
                                    "flex": 1,
                                    "action": {
                                        "type": "message",
                                        "label": m,
                                        "text": f"list {m}",
                                    },
                                },
                                {
                                    "type": "text",
                                    "text": "子類 >",
                                    "size": "xs",
                                    "color": MODULE_COLORS["todo_accent"],
                                    "align": "end",
                                    "gravity": "center",
                                    "action": {
                                        "type": "message",
                                        "label": "子類",
                                        "text": f"subcat {m}",
                                    },
                                },
                            ],
                        },
                        create_action_row([
                            {
                                "label": "更名",
                                "value": f"rename_cat {m} -> ",
                                "style": "secondary",
                            },
                            {
                                "label": "新增",
                                "value": f"新增 {m}",
                                "style": "primary",
                                "color": MODULE_COLORS["todo_accent"],
                            },
                        ]),
                    ],
                }
                contents.append(row)
                if idx < len(spec["items"]) - 1: contents.append({"type": "separator", "margin": "md", "color": "#EEEEEE"})

        bubbles.append(
            create_module_bubble(
                spec["header"],
                contents,
                footer_contents=[bubble_footer],
                header_color="#F5F5F5",
                header_text_color=MODULE_COLORS["text"],
                size="mega",
            )
        )

    if has_next:
        bubbles.append(
            create_module_bubble(
                "下一頁",
                [{"type": "text", "text": "還有更多分類，請前往下一頁。", "size": "sm", "wrap": True}],
                footer_contents=[
                    create_action_row([{
                        "label": "下一頁",
                        "value": f"{base_command} @{next_offset}",
                        "style": "primary",
                        "color": MODULE_COLORS["todo_accent"],
                    }])
                ],
                header_color=MODULE_COLORS["todo_accent"],
                size="mega",
            )
        )

    return create_module_carousel(bubbles)

def create_simple_list_flex(
    title,
    items,
    prefix="",
    base_command="list",
    context_type="main",
    offset=0,
    next_command=None,
):
    if not items:
        return create_empty_state(
            title,
            "目前沒有資料，新增待辦後會顯示在這裡。",
            "新增事項",
            "新增",
            header_color=MODULE_COLORS["todo_accent"],
            action_color=MODULE_COLORS["todo_accent"],
        )

    chunks = [items[index:index + 20] for index in range(0, len(items), 20)]
    page_size = 9
    display_chunks = chunks[offset:offset + page_size]
    has_next = len(chunks) > offset + page_size
    next_offset = offset + page_size
    bubbles = []
    bubble_footer = create_context_navigation_footer("search", "#" if prefix == "#" else "@")

    if not display_chunks:
        return _create_out_of_range_page(title, next_command or base_command)

    for idx, chunk in enumerate(display_chunks, start=offset):
        rows = []
        for i in range(0, len(chunk), 2):
            pair = chunk[i:i+2]; row_contents = []
            for item, count in pair:
                display_name = f"{prefix}{item}"
                if count > 0: display_name += f" ({count})"
                row_contents.append(
                    create_filter_chip(
                        display_name,
                        f"{base_command} {prefix}{item}",
                        action_label=item,
                        color="#5D4037",
                    )
                )
            if len(pair) == 1:
                row_contents.append({"type": "box", "layout": "vertical", "flex": 1, "contents": []})
            rows.append({"type": "box", "layout": "horizontal", "spacing": "sm", "margin": "sm", "contents": row_contents})
        bubbles.append(
            create_module_bubble(
                f"{title} ({idx + 1}/{len(chunks)})",
                rows,
                footer_contents=[bubble_footer],
                header_color="#F5F5F5",
                header_text_color=MODULE_COLORS["text"],
                body_spacing="none",
                size="mega",
            )
        )

    if has_next:
        bubbles.append(
            create_module_bubble(
                "下一頁",
                [{"type": "text", "text": f"{title}還有更多內容，請前往下一頁。", "size": "sm", "wrap": True}],
                footer_contents=[
                    create_action_row([{
                        "label": "下一頁",
                        "value": f"{next_command or base_command} @{next_offset}",
                        "style": "primary",
                        "color": MODULE_COLORS["todo_accent"],
                    }])
                ],
                header_color=MODULE_COLORS["todo_accent"],
                size="mega",
            )
        )

    return create_module_carousel(bubbles)

def create_help_flex_message():
    def make_bubble(title, color, items):
        contents = []
        for icon, cmd, desc, fill_text in items:
            contents.append({"type": "box", "layout": "horizontal", "spacing": "md", "margin": "md", "contents": [
                {"type": "text", "text": icon, "flex": 0, "size": "sm"},
                {"type": "box", "layout": "vertical", "flex": 1, "contents": [
                    {"type": "text", "text": cmd, "weight": "bold", "size": "sm", "color": "#424242",
                     "action": {
                         "type": "postback",
                         "label": cmd,
                         "data": f"action=help_prefill&command={cmd}",
                         "inputOption": "openKeyboard",
                         "fillInText": fill_text
                     }},
                    {"type": "text", "text": desc, "size": "xxs", "color": "#999999", "wrap": True}
                ]}
            ]})
            contents.append({"type": "separator", "margin": "md", "color": "#F0F0F0"})
        if contents: contents.pop()

        return create_module_bubble(
            title,
            contents,
            footer_contents=[create_context_navigation_footer("help")],
            header_color=color,
            size="mega",
        )

    bubbles = [
        make_bubble("📝 基本操作", MODULE_COLORS["todo_accent"], [
            ("➕", "新增", "逐步引導新增待辦事項", "新增 "),
            ("✅", "完成 <ID>", "標記事項為已完成 (多筆用逗號)", "完成 "),
            ("🗑️", "刪除 <ID>", "移除待辦事項 (多筆用逗號)", "刪除 "),
            ("♻️", "復原 <ID>", "恢復已刪除的待辦事項", "復原 "),
            ("✏️", "編輯 <ID>", "修改事項名稱或地點", "編輯 ")
        ]),
        make_bubble("🔍 查詢與管理", "#8D6E63", [
            ("📁", "cat", "管理主分類（更名、快速新增）", "cat"),
            ("🌿", "subcat", "查看所有子分類事項分佈", "subcat"),
            ("🏷️", "tags", "依標籤瀏覽所有事項", "tags"),
            ("📍", "places", "依地點瀏覽所有事項", "places"),
            ("📜", "list", "列出所有未完成事項", "list")
        ]),
        make_bubble("⚡ 快捷語法", MODULE_COLORS["success"], [
            ("⌨️", "主+子+內容", "新增事項可包含 #標籤 與 @地點", "追劇清單 + 言情 + 事項 #標籤 @地點"),
            ("🚀", "主+子+A,B,C", "批次新增多個事項", "追劇清單 + 言情 + 事項 #標籤 @地點"),
            ("🏷️", "#標籤名", "快速搜尋特定標籤", "#待播"),
            ("📍", "@地點名", "快速搜尋特定地點", "@地點"),
            ("💡", "list 主分類/子分類", "直接進入特定路徑清單", "list 主分類/子分類")
        ]),
        make_bubble("🤖 助理模組切換", MODULE_COLORS["header_alt"], [
            ("📝", "@待辦", "切換至待辦事項管理模式", "@待辦"),
            ("📈", "@投資", "切換至投資狀態記錄模式", "@投資"),
            ("💬", "@佳句", "切換至佳句記錄模式", "@佳句"),
            ("👔", "@名片", "切換至個人名片模式", "@名片"),
            ("📊", "dashboard", "查看個人視覺化看板", "dashboard")
        ])
    ]
    return create_module_carousel(bubbles)

