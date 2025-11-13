import os
from dotenv import load_dotenv
from notion_client import Client
from notion_client.errors import APIResponseError
import json

load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

# Инициализация клиента
notion = Client(auth=NOTION_TOKEN)

def create_page_in_database():
    """
    Создаём страницу в базе с минимальным набором свойств
    (предполагается, что в базе есть свойство 'Name' (title) и, например, 'Tags' (multi-select)).
    """
    try:
        page = notion.pages.create(
            parent={"database_id": DATABASE_ID},
            properties={
                "Name": {
                    "title": [
                        {"text": {"content": "Демо-страница через API"}}
                    ]
                },
                "Tags": {
                    "multi_select": [{"name": "demo"}, {"name": "api"}]
                },
            },
            # Можно сразу добавить иконку/обложку
            icon={"type": "emoji", "emoji": "⚙️"},
            cover={
                "type": "external",
                "external": {"url": "https://images.unsplash.com/photo-1522071820081-009f0129c71c"}
            }
        )
        page_id = page["id"]
        print(f"Создана страница: {page_id}")
        return page_id
    except APIResponseError as e:
        print("Ошибка Notion API при создании страницы:", e)
        raise

def append_content_blocks(page_id):
    """
    Добавляем несколько блоков в созданную страницу.
    """
    try:
        resp = notion.blocks.children.append(
            block_id=page_id,
            children=[
                {
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [{"type": "text", "text": {"content": "Содержимое страницы"}}]
                    },
                }
            ],
        )

        inline_db = notion.databases.create(
            parent={
                "type": "page_id",
                "page_id": page_id
            },
            is_inline=True,
            properties={
                "Name": {"title": {}},
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Todo", "color": "red"},
                            {"name": "Doing", "color": "yellow"},
                            {"name": "Done", "color": "green"}
                        ]
                    }
                }
            }
        )

        print("Created inline database:", inline_db)

        # Вернём ID первого абзаца, чтобы показать пример обновления блока
        first_paragraph = next(
            (c for c in resp["results"] if c["type"] == "paragraph"),
            None
        )
        return first_paragraph["id"] if first_paragraph else None
    except APIResponseError as e:
        print("Ошибка Notion API при добавлении блоков:", e)
        raise

def update_page_properties(page_id):
    """
    Обновляем свойства страницы (например, переименуем и поменяем теги).
    """
    try:
        notion.pages.update(
            page_id=page_id,
            properties={
                "Name": {
                    "title": [
                        {"type": "text", "text": {"content": "Демо-страница (обновлено)"}}
                    ]
                },
                "Tags": {
                    "multi_select": [{"name": "updated"}]
                },
            }
        )
        print("Свойства страницы обновлены.")
    except APIResponseError as e:
        print("Ошибка Notion API при обновлении свойств страницы:", e)
        raise

def update_block_text(block_id):
    """
    Обновляем содержимое конкретного блока (пример — абзац).
    Для других типов блоков меняется соответствующее поле (to_do, callout, heading_2 и т.п.).
    """
    if not block_id:
        print("Нет ID абзаца для обновления — пропускаем.")
        return
    try:
        notion.blocks.update(
            block_id=block_id,
            paragraph={
                "rich_text": [
                    {"type": "text", "text": {"content": "Текст абзаца обновлён через API."}}
                ]
            }
        )
        print("Текст абзаца обновлён.")
    except APIResponseError as e:
        print("Ошибка Notion API при обновлении блока:", e)
        raise

def get_page_and_print(page_id):
    try:
        page = notion.pages.retrieve(page_id)
        string = json.dumps(page, indent=4)
        print(string)

        print("===CHILDREN====================")

        children = notion.blocks.children.list(page_id)
        string = json.dumps(children, indent=4)
        print(string)

    except APIResponseError as e:
        print("Fucked up", e)
        raise


def run_full_scenario():
    # 1) Создание страницы
    print(NOTION_TOKEN)
    print(DATABASE_ID)
    new_page_id = create_page_in_database()
    print(new_page_id)


    # 2) Добавление контента (и захватим ID абзаца для обновления)
    paragraph_id = append_content_blocks(new_page_id)

    # 3) Обновление свойств страницы
    update_page_properties(new_page_id)

    # 4) Обновление текста блока-абзаца
    update_block_text(paragraph_id)

if __name__ == "__main__":
    get_page_and_print("2a70f397-0d4b-81ed-9e88-f88a8d02c976")