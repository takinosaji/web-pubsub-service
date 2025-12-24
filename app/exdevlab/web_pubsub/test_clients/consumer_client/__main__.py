import click
import requests
import socketio
import time
import pip_system_certs.wrapt_requests
from concurrent.futures.thread import ThreadPoolExecutor

@click.command()
@click.option('--url', help='WebSockets server url', default='http://localhost:3000')
@click.option('--api-path', 'api_path', help='Path to API', default='/api')
@click.option('--socketio-endpoint', 'socketio_endpoint', help='Path to API', default='/socket.io')
@click.option('--channel', help='Target channel to listen to messages from', default='/')
@click.option('--duration-sec', 'duration_sec', help='Duration of consumer work', default=86400)
@click.option('--workers', help='Number of worker processes', default=1, type=int)
def receive_messages(url,
                     api_path,
                     socketio_endpoint,
                     channel,
                     duration_sec,
                     workers):
    url = url[:-1] if url[-1] == '/' else url
    api_path = api_path if api_path[0] == '/' else f'/{api_path}'
    channel = channel if channel[0] == '/' else f'/{channel}'
    requests.put(url + api_path + '/channels' + channel, verify=True)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(worker_task, url, socketio_endpoint, channel, duration_sec, i + 1) for i in range(workers)]
        for future in futures:
            future.result()
        executor.shutdown(wait=True)

def worker_task(url, socketio_endpoint, channel, duration_sec, worker_id):
    sio = socketio.Client(logger=True, engineio_logger=True)

    @sio.on('*', namespace=channel)
    def on_any(event, data):
        print(f"Worker {worker_id} received message: {event} - {data}")

    @sio.on('disconnect', namespace=channel)
    def disconnect():
        print(f"Worker {worker_id} disconnected from server namespace {channel}")

    @sio.on('connect', namespace=channel)
    def connect():
        print(f"Worker {worker_id} connected to server namespace {channel}")

    sio.connect(url, namespaces=[channel], socketio_path=socketio_endpoint)
    print(f"Worker {worker_id} connected to server")

    start_time = time.time()

    try:
        while True:
            if time.time() - start_time > duration_sec:
                break

            time.sleep(1)
    finally:
        sio.disconnect()
        print(f"Worker {worker_id} disconnected from server")

if __name__ == '__main__':
    receive_messages()