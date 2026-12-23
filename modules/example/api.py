from flask import Blueprint, jsonify, request

from modules.example import models as db


example_api = Blueprint("example_api", __name__)


@example_api.get("/api/example/items")
def list_items():
    user_id = request.args.get("user_id", "default_user")
    items = db.list_example_items(user_id)
    return jsonify(
        {
            "status": "success",
            "items": [
                {
                    "id": item.id,
                    "title": item.title,
                    "note": item.note,
                    "created_at": item.created_at.isoformat() if item.created_at else None,
                }
                for item in items
            ],
        }
    ), 200


@example_api.post("/api/example/items")
def add_item():
    data = request.json or {}
    user_id = data.get("user_id", "default_user")
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title 為必填"}), 400
    item_id = db.add_example_item(user_id, title, data.get("note", ""))
    return jsonify({"status": "success", "id": item_id}), 200


@example_api.delete("/api/example/items/<int:item_id>")
def delete_item(item_id):
    user_id = request.args.get("user_id", "default_user")
    if db.delete_example_item(user_id, item_id):
        return jsonify({"status": "success"}), 200
    return jsonify({"error": "找不到該資料"}), 404
