import flet as ft
from redis_conn import get_connection
import threading
import json

client = get_connection()
client.delete('lots')

lot_list = {}

def main(page: ft.Page):
    page.title = 'Аукцион онлайн'
    page.height = 500
    page.width = 800

    lot_name_column = ft.Column(width=200, controls=[ft.Text('Название лота')])
    lot_price_column = ft.Column(width=200, controls=[ft.Text('Текущая стоимость')])
    lot_state_column = ft.Column(width=200, controls=[ft.Text('Состояние')])

    score_field = ft.TextField(label='Введите начальную стоимость', width=200)
    adding_field = ft.TextField(label='Введите название лота', width=300)

    def add_lot():
        lot_name = adding_field.value.strip()
        lot_score = score_field.value.strip()
        lot_status = 'Created'

        if not lot_name or not lot_score:
            return

        lot_score = float(lot_score)

        lot_key = f"lot:{lot_name}"
        lot_list[lot_key] = [lot_score, lot_status]

        lot_name_column.controls.append(ft.Text(lot_name))
        lot_price_column.controls.append(ft.Text(str(lot_score)))
        lot_state_column.controls.append(ft.Text(lot_status))

        client.hset(lot_key, mapping={"Score": lot_score, "Status": lot_status})
        client.expire(lot_key, 30)

        client.sadd('lots', lot_name)

        adding_field.value = ''
        score_field.value = ''

        page.update()


    def listen_for_updates():
        pubsub = client.pubsub()
        pubsub.subscribe('lots_chanel')

        for message in pubsub.listen():
            if message['type'] == 'message':
                status_update = json.loads(message['data'])
                lot_name = status_update['lot_name']

                lot_key = f'lot:{lot_name}'
                lot_score = client.hget(lot_key, 'Score')
                lot_status = client.hget(lot_key, 'Status')
                lot_index = lot_name_column.controls.index(ft.Text(lot_name))

                if lot_score:
                    lot_list[lot_key] = [lot_score, lot_status]
                    lot_price_column.controls[lot_index] = ft.Text(str(lot_score))
                else:
                    lot_list[lot_key] = [lot_list[lot_key][0], lot_status]

                lot_state_column.controls[lot_index] = ft.Text(lot_status)
                page.update()



    adding_button = ft.Button(content='Добавить', width=200, align=ft.Alignment.CENTER_RIGHT, on_click=add_lot)

    page.add(ft.Row([
        adding_field,
        score_field,
        adding_button,
    ]), ft.Row([
        lot_name_column,
        lot_price_column,
        lot_state_column,
    ]))



    threading.Thread(target=listen_for_updates, daemon=True).start()


ft.run(main)