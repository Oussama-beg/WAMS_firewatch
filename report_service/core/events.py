"""Code map: Report service: fire reports, comments, voting, and report events. File: events.py."""
import json, logging, os
import pika
logger=logging.getLogger(__name__)
# Function publish_report_created: Publish a durable RabbitMQ event after a report is committed to PostgreSQL.
def publish_report_created(report):
    url=os.getenv('RABBITMQ_URL','amqp://firewatch:firewatch_dev_password@rabbitmq:5672/%2F')
    try:
        params=pika.URLParameters(url)
        connection=pika.BlockingConnection(params)
        channel=connection.channel()
        channel.exchange_declare(exchange='firewatch.events',exchange_type='topic',durable=True)
        # Declare and bind the durable queue here as well as in the worker. This prevents
        # reports created before the worker starts from being silently discarded.
        channel.queue_declare(queue='notifications.report-created',durable=True)
        channel.queue_bind(exchange='firewatch.events',queue='notifications.report-created',routing_key='report.created')
        channel.confirm_delivery()
        channel.basic_publish(exchange='firewatch.events',routing_key='report.created',body=json.dumps({'event':'report.created','report':report}).encode(),properties=pika.BasicProperties(delivery_mode=2,content_type='application/json'),mandatory=True)
        connection.close()
    except Exception:
        # Publishing must not roll back a report; production deployments should add an outbox retry.
        logger.exception('Could not publish report.created event')
