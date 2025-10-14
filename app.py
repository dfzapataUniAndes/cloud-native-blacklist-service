from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from datetime import datetime
import os
import re

app = Flask(__name__)

# Configuración de base de datos
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 
    'postgresql://postgres:password@localhost:5432/blacklist_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuración JWT
app.config['JWT_SECRET_KEY'] = 'blacklist-secret-key-2024'  # Token estático para simplicidad

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Modelo de datos
class BlacklistedEmail(db.Model):
    __tablename__ = 'blacklisted_emails'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False)
    app_uuid = db.Column(db.String(36), nullable=False)
    blocked_reason = db.Column(db.String(255))
    ip_address = db.Column(db.String(45), nullable=False)  # IPv4/IPv6
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('email', 'app_uuid', name='unique_email_app'),)

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.route('/auth/token', methods=['POST'])
def create_token():
    # Token estático para simplicidad académica
    from flask_jwt_extended import create_access_token
    access_token = create_access_token(identity='blacklist-service')
    return jsonify({'access_token': access_token}), 200

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'blacklist-service'}), 200

@app.route('/blacklists', methods=['POST'])
@jwt_required()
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
        
        # Obtener IP del cliente
        client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        if client_ip and ',' in client_ip:
            client_ip = client_ip.split(',')[0].strip()
        
        # Verificar si ya existe
        existing = BlacklistedEmail.query.filter_by(email=email, app_uuid=app_uuid).first()
        if existing:
            return jsonify({'error': 'Email already blacklisted'}), 409
        
        # Agregar a la lista negra
        blacklisted_email = BlacklistedEmail(
            email=email,
            app_uuid=app_uuid,
            blocked_reason=blocked_reason,
            ip_address=client_ip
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
@jwt_required()
def check_blacklist(email):
    try:
        email = email.lower().strip()
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Buscar en cualquier app_uuid (lista negra global)
        blacklisted = BlacklistedEmail.query.filter_by(email=email).first()
        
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