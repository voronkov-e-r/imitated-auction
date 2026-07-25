import time
from redis_conn import get_connection
import random
import json

client = get_connection()


def random_buy(lot_key:str):
    rand = random.randint(1, 2)
    if rand == 1:
        lot_score = float(client.hget(lot_key, 'Score'))
        lot_status = client.hget(lot_key, 'Status')

        lot_score += random.randint(100, 1000)

        client.hset(lot_key, mapping={"Score": lot_score, "Status": lot_status})
        client.expire(lot_key, 30)

        client.publish('lots_chanel', json.dumps({
            'lot_name': lot_key[4:]
        }))


def main():
    while True:
        lot_names = client.smembers('lots')

        for name in lot_names:
            lot_key = f"lot:{name}"

            if client.ttl(lot_key) == -2:
                client.hset(lot_key, 'Status', 'Completed')
                client.publish('lots_chanel', json.dumps({
                    'lot_name': name
                }))
            elif client.ttl(lot_key) == -1:
                continue

            lot_score = client.hget(lot_key, 'Score')
            lot_status = client.hget(lot_key, 'Status')

            if lot_status == 'Created':
                client.hset(lot_key, mapping={"Score": lot_score, "Status": 'For sale'})
                client.expire(lot_key, 30)
                client.publish('lots_chanel', json.dumps({
                    'lot_name': name
                }))
                continue

            if lot_status == 'Completed':
                continue

            random_buy(lot_key)

        time.sleep(10)



if __name__ == '__main__':
    main()