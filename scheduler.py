from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timezone
from mailer import send_email
from models import db, Content, Subscriber
import os
from dotenv import load_dotenv

load_dotenv()
INTERVAL = int(os.getenv('SCHEDULER_INTERVAL_SECONDS', 60))

def _job_send_due_content(app):
    with app.app_context():
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        due = Content.query.filter(Content.sent == False, Content.scheduled_time <= now).all()
        for c in due:
            subs = Subscriber.query.filter_by(topic_id=c.topic_id, active=True).all()
            for s in subs:
                try:
                    send_email(s.email, c.title, c.body)
                except Exception as e:
                    print('Failed to send to', s.email, e)
            c.sent = True
            c.last_sent_at = datetime.utcnow()
            db.session.add(c)
            db.session.commit()

def start_scheduler(app):
    scheduler = BackgroundScheduler()
    scheduler.add_job(lambda: _job_send_due_content(app), 'interval', seconds=INTERVAL, id='send_due_content')
    scheduler.start()
    print('Scheduler started, interval:', INTERVAL)
    return scheduler
