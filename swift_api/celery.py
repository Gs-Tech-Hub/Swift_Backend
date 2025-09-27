import os 
from celery import Celery

# set the default django setting module for 'celery' program
os.environ.setdefault('DJANGO_SETTING_MODEL', 'swift_api.settings')

app = Celery('swift_api')

# load settings from django settings using CELERY prefix
app.config_from_object('django.conf:settings', namespace='CELERY')

# autodiscover tasks from all registered apps
app.autodiscover_tasks()