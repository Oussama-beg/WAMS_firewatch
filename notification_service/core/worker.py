"""Code map: Notification service: in-app notification records and email-only notification delivery. File: worker.py."""
import os, json, time, logging, requests, django
from pathlib import Path
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
django.setup()
from core.models import Notification
from core.views import send_channels
import pika
logging.basicConfig(level=logging.INFO)
log=logging.getLogger('firewatch.notification-worker')
RABBIT=os.getenv('RABBITMQ_URL','amqp://firewatch:firewatch_dev_password@rabbitmq:5672/%2F')
AUTH=os.getenv('AUTH_SERVICE_URL','http://auth-service:8010')
GEO=os.getenv('GEO_SERVICE_URL','http://geolocation-service:8010')
INTERNAL=os.getenv('INTERNAL_SERVICE_TOKEN','dev-internal-service-token')
NOTIFY=os.getenv('NOTIFICATION_SERVICE_TOKEN','dev-notification-token')
# Function create_notification: Create a notification record and attempt its enabled delivery channels.
def create_notification(recipient_id,report_id,message,kind):
    # Apply preferences before persisting an in-app notification.
    response=requests.get(AUTH+'/internal/users',headers={'X-Internal-Token':INTERNAL},timeout=10)
    response.raise_for_status()
    user=next((u for u in response.json() if int(u['id'])==int(recipient_id)),None)
    if not user:return
    if kind=='nearby_fire' and not user.get('notify_nearby_fires'):return
    n=Notification.objects.create(recipient_id=int(recipient_id),report_id=int(report_id),message=message,notification_type=kind)
    send_channels(n)
# Function handle: Process a report-created event and ask Geolocation for matching recipients.
def handle(event):
    if event.get('event')!='report.created':return
    report=event['report'];rid=report['id'];author=report['author_id']
    response=requests.post(GEO+'/internal/matching-users',headers={'X-Internal-Token':INTERNAL},json={'report_id':rid,'author_id':author,'latitude':report.get('latitude'),'longitude':report.get('longitude'),'report_area':report.get('report_area')},timeout=20)
    response.raise_for_status()
    for match in response.json():
        where='inside one of your selected alert areas' if match.get('matched_by')=='alert_area' else f"{match.get('distance_km')} km from your saved location"
        create_notification(match['recipient_id'],rid,f"A possible fire was reported {where}.",'nearby_fire')
# Function main: Connect to RabbitMQ and consume report-created events continuously.
def main():
    while True:
        try:
            connection=pika.BlockingConnection(pika.URLParameters(RABBIT));channel=connection.channel()
            channel.exchange_declare(exchange='firewatch.events',exchange_type='topic',durable=True)
            channel.queue_declare(queue='notifications.report-created',durable=True)
            channel.queue_bind(exchange='firewatch.events',queue='notifications.report-created',routing_key='report.created')
            channel.basic_qos(prefetch_count=1)
            # Function callback: callback handles part of this module service workflow.
            def callback(ch,method,props,body):
                try:handle(json.loads(body));ch.basic_ack(delivery_tag=method.delivery_tag)
                except Exception:log.exception('Event processing failed; message will be retried');ch.basic_nack(delivery_tag=method.delivery_tag,requeue=True);time.sleep(3)
            channel.basic_consume(queue='notifications.report-created',on_message_callback=callback);log.info('Waiting for report.created events');channel.start_consuming()
        except Exception:log.exception('RabbitMQ unavailable; retrying in 5 seconds');time.sleep(5)
if __name__=='__main__':main()
