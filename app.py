from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import re

app = Flask(__name__)

# Configuración de base de datos
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 
    'postgresql://postgres:password@localhost:5432/blacklist_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de datos
class BlacklistedEmail(db.Model):
    __tablename__ = 'blacklisted_emails'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    app_uuid = db.Column(db.String(36), nullable=False)
    blocked_reason = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'blacklist-service'}), 200

@app.route('/blacklists', methods=['POST'])
def add_to_blacklist():
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'app_uuid' not in data:
            return jsonify({'error': 'Email and app_uuid are required'}), 400
        
        email = data['email'].lower().strip()
        app_uuid = data['app_uuid']
        blocked_reason = data.get('blocked_reason', 'No reason provided')
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Verificar si ya existe
        existing = BlacklistedEmail.query.filter_by(email=email, app_uuid=app_uuid).first()
        if existing:
            return jsonify({'error': 'Email already blacklisted'}), 409
        
        # Agregar a la lista negra
        blacklisted_email = BlacklistedEmail(
            email=email,
            app_uuid=app_uuid,
            blocked_reason=blocked_reason
        )
        
        db.session.add(blacklisted_email)
        db.session.commit()
        
        return jsonify({
            'message': 'Email added to blacklist successfully',
            'email': email,
            'app_uuid': app_uuid
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/blacklists/<email>', methods=['GET'])
def check_blacklist(email):
    try:
        app_uuid = request.args.get('app_uuid')
        
        if not app_uuid:
            return jsonify({'error': 'app_uuid parameter is required'}), 400
        
        email = email.lower().strip()
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        blacklisted = BlacklistedEmail.query.filter_by(email=email, app_uuid=app_uuid).first()
        
        if blacklisted:
            return jsonify({
                'blacklisted': True,
                'email': email,
                'blocked_reason': blacklisted.blocked_reason,
                'created_at': blacklisted.created_at.isoformat()
            }), 200
        else:
            return jsonify({
                'blacklisted': False,
                'email': email
            }), 200
            
    except Exception as e:
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/blacklists', methods=['GET'])
def list_blacklisted():
    try:
        app_uuid = request.args.get('app_uuid')
        
        if not app_uuid:
            return jsonify({'error': 'app_uuid parameter is required'}), 400
        
        blacklisted_emails = BlacklistedEmail.query.filter_by(app_uuid=app_uuid).all()
        
        result = []
        for item in blacklisted_emails:
            result.append({
                'email': item.email,
                'blocked_reason': item.blocked_reason,
                'created_at': item.created_at.isoformat()
            })
        
        return jsonify({
            'blacklisted_emails': result,
            'total': len(result)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Internal server error'}), 500

# Crear tablas al iniciar
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)