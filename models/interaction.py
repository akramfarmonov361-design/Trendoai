from datetime import datetime
from extensions import db


class PushSubscription(db.Model):
    """Web Push obunachilari"""
    __tablename__ = 'push_subscription'

    id = db.Column(db.Integer, primary_key=True)
    endpoint = db.Column(db.String(500), nullable=False, unique=True)
    p256dh = db.Column(db.String(200), nullable=False)
    auth = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f'<PushSubscription {self.id}>'

    def to_json(self):
        return {
            'endpoint': self.endpoint,
            'keys': {
                'p256dh': self.p256dh,
                'auth': self.auth,
            },
        }


class Lead(db.Model):
    """Lead Magnet va Chatbot orqali yig'ilgan sovuq klientlar (bazamiz)"""
    __tablename__ = 'lead'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(100), nullable=False)  # tel yoki telegram username
    source = db.Column(db.String(50), default='Lead Magnet')  # Lead Magnet, AI Chat, etc
    status = db.Column(db.String(20), default='new')  # new, contacted, in_progress, completed, cancelled
    admin_note = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def __repr__(self):
        return f'<Lead {self.id} - {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'contact': self.contact,
            'source': self.source,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class TrafficStat(db.Model):
    """Google, Yandex, AI-qidiruv va boshqa kanallar bo'yicha kunlik tashrif statistikasi."""
    __tablename__ = 'traffic_stat'
    __table_args__ = (
        db.UniqueConstraint('day', 'source', 'path', name='uq_traffic_day_source_path'),
    )

    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.Date, nullable=False, index=True)
    source = db.Column(db.String(32), nullable=False, index=True)
    path = db.Column(db.String(200), nullable=False)
    visits = db.Column(db.Integer, nullable=False, default=0)

    def __repr__(self):
        return f'<TrafficStat {self.day} {self.source} {self.path}: {self.visits}>'
