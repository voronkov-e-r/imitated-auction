import redis
import flet as ft
from redis_conn import get_connection

client = get_connection()

lot_list = {}

def main(page: ft.Page):
    page.title = 'Аукцион онлайн'
    page.height = 500
    page.width = 800

    lots_column = ft.Column()
    score_field = ft.TextField(label='Введите начальную стоимость', width=50)
    adding_field = ft.TextField(label='Введите название лота', width=300)

    def add_lot():
        lot_name = adding_field.value.strip()
        lot_score = float(score_field.value.strip())
        lot_status = 'Created'

        if not lot_name or not lot_score:
            return

        lot_key = f"lot{lot_name}"
        lot_list[lot_key] = [lot_score, lot_status]
        return

    adding_button = ft.Button(content='Добавить', width=200, align=ft.Alignment.CENTER_RIGHT, on_click=add_lot)

    page.add(ft.Row([
        adding_field,
        score_field,
        adding_button,
    ]))



    page.update()

    return

ft.run(main)