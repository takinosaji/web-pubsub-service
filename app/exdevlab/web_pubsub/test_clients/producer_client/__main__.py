from uuid import uuid4

import click
import requests
import socketio
import time
import pip_system_certs.wrapt_requests
from concurrent.futures import ThreadPoolExecutor

@click.command()
@click.option('--url', help='WebSockets server url', default='http://localhost:3000')
@click.option('--api-path', 'api_path', help='Path to API', default='/api')
@click.option('--socketio-endpoint', 'socketio_endpoint', help='Path to API', default='/socket.io')
@click.option('--channel', help='Target channel to post messages into', default='/')
@click.option('--message-rate-per-sec', 'message_rate_per_sec', help='Message rate per second', default=1)
@click.option('--duration-sec', 'duration_sec', help='Duration of producer work', default=10)
@click.option('--workers', help='Number of worker threads', default=1, type=int)
def send_messages(url,
                  api_path,
                  socketio_endpoint,
                  channel,
                  message_rate_per_sec,
                  duration_sec,
                  workers):
    url = url[:-1] if url[-1] == '/' else url
    api_path = api_path if api_path[0] == '/' else f'/{api_path}'
    channel = channel if channel[0] == '/' else f'/{channel}'
    requests.put(url + api_path + '/channels' + channel, verify=True)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(worker_task, url, socketio_endpoint, channel, message_rate_per_sec, duration_sec, i + 1) for i in range(workers)]
        for future in futures:
            future.result()
        executor.shutdown(wait=True)

def worker_task(url, socketio_endpoint, channel, message_rate_per_sec, duration_sec, worker_id):
    sio = socketio.Client(logger=True, engineio_logger=True)

    sio.connect(url, namespaces=[channel], socketio_path=socketio_endpoint)
    print(f"Worker {worker_id} connected to server")

    start_time = time.time()
    count = 0

    try:
        while True:
            message_data = {'data': f'Worker {worker_id} - Message {count + 1}', 'workflowId__': str(uuid4())}
            sio.emit('message', message_data, namespace=channel)
            count += 1
            print(f"Worker {worker_id} sent message {message_data} to {channel}")

            if time.time() - start_time > duration_sec:
                break

            time.sleep(1 / message_rate_per_sec)

    finally:
        sio.disconnect()
        print(f"Worker {worker_id} disconnected from server")

if __name__ == '__main__':
    send_messages()