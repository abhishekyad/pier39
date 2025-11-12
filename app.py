from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv
from models import db, Topic, Subscriber, Content
from scheduler import start_scheduler

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///newsletter.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    @app.route('/health')
    def health():
        return jsonify({'status': 'ok'})

    @app.route('/init-db', methods=['POST'])
    def init_db():
        db.create_all()
        return jsonify({'msg': 'db initialized'})

    @app.route('/topics', methods=['POST'])
    def create_topic():
        data = request.json or {}
        name = data.get('name')
        desc = data.get('description')
        if not name:
            return jsonify({'error': 'name required'}), 400
        t = Topic(name=name, description=desc)
        db.session.add(t)
        db.session.commit()
        return jsonify({'id': t.id, 'name': t.name}), 201

    @app.route('/topics', methods=['GET'])
    def list_topics():
        topics = Topic.query.all()
        return jsonify([{'id': t.id, 'name': t.name, 'description': t.description} for t in topics])

    @app.route('/subscribers', methods=['POST'])
    def add_subscriber():
        data = request.json or {}
        email = data.get('email')
        topic_id = data.get('topic_id')
        if not email or not topic_id:
            return jsonify({'error': 'email and topic_id required'}), 400
        s = Subscriber(email=email, topic_id=topic_id)
        db.session.add(s)
        db.session.commit()
        return jsonify({'id': s.id, 'email': s.email}), 201

    @app.route('/subscribers', methods=['GET'])
    def list_subscribers():
        subs = Subscriber.query.all()
        return jsonify([{'id': s.id, 'email': s.email, 'topic_id': s.topic_id, 'active': s.active} for s in subs])

    @app.route('/content', methods=['POST'])
    def add_content():
        data = request.json or {}
        title = data.get('title')
        body = data.get('body')
        topic_id = data.get('topic_id')
        scheduled_time = data.get('scheduled_time')
        if not (title and body and topic_id and scheduled_time):
            return jsonify({'error': 'title, body, topic_id, scheduled_time required'}), 400
        try:
            dt = datetime.fromisoformat(scheduled_time)
        except Exception:
            return jsonify({'error': 'scheduled_time must be ISO8601'}), 400
        c = Content(title=title, body=body, topic_id=topic_id, scheduled_time=dt)
        db.session.add(c)
        db.session.commit()
        return jsonify({'id': c.id, 'title': c.title}), 201

    @app.route('/content', methods=['GET'])
    def list_content():
        cs = Content.query.order_by(Content.scheduled_time.desc()).all()
        return jsonify([{
            'id': c.id,
            'title': c.title,
            'topic_id': c.topic_id,
            'scheduled_time': c.scheduled_time.isoformat(),
            'sent': c.sent
        } for c in cs])

    return app

if __name__ == '__main__':
    app = create_app()
    start_scheduler(app)
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)))