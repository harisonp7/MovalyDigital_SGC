import os
from flask import Flask, send_from_directory, jsonify, request, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import jwt
import uuid
import json

from models.database import db, Usuario, Condominio, Assembleia, PautaAssembleia, OpcaoVoto, Votacao, Voto, PresencaAssembleia, Procuracao, Morador, Unidade, Vaga, Sorteio, ParticipanteSorteio
from models.database import UserRole, UserStatus, AssembleiaStatus, AssembleiaTipo, PautaTipo, VotacaoStatus, ProcuracaoStatus, SorteioStatus, SorteioTipo

app = Flask(__name__, static_folder='static', static_url_path='')

# Configuration
app.config['SECRET_KEY'] = 'movaly-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movaly.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
CORS(app, origins=["*"], supports_credentials=True)

# JWT Configuration
JWT_SECRET = 'movaly-jwt-secret-2025'
JWT_ALGORITHM = 'HS256'

def generate_jwt_token(user_data):
    """Generate JWT token for user"""
    payload = {
        'user_id': user_data['id'],
        'email': user_data['email'],
        'perfil': user_data['perfil'],
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_jwt_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def get_current_user():
    """Get current user from JWT token"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    payload = verify_jwt_token(token)
    if not payload:
        return None
    
    user = Usuario.query.get(payload['user_id'])
    return user

def require_auth(f):
    """Decorator to require authentication"""
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Routes for serving frontend
@app.route('/')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static_files(path):
    if path.startswith('api/'):
        return jsonify({'error': 'API endpoint not found'}), 404
    
    # Check if file exists in static folder
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        # Serve index.html for client-side routing
        return send_from_directory(app.static_folder, 'index.html')

# API Routes
@app.route('/api/health')
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})

# Authentication Routes
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    senha = data.get('senha')
    
    if not email or not senha:
        return jsonify({'detail': 'Email e senha são obrigatórios'}), 400
    
    user = Usuario.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.senha_hash, senha):
        return jsonify({'detail': 'Credenciais inválidas'}), 401
    
    user_data = {
        'id': user.id,
        'nome': user.nome,
        'email': user.email,
        'perfil': user.perfil.value,
        'status': user.status.value,
        'created_at': user.created_at.isoformat()
    }
    
    token = generate_jwt_token(user_data)
    
    return jsonify({
        'access_token': token,
        'token_type': 'bearer',
        'user': user_data
    })

@app.route('/api/auth/me', methods=['GET'])
@require_auth
def get_current_user_info():
    user = get_current_user()
    return jsonify({
        'id': user.id,
        'nome': user.nome,
        'email': user.email,
        'perfil': user.perfil.value,
        'status': user.status.value,
        'created_at': user.created_at.isoformat()
    })

@app.route('/api/auth/init-db', methods=['POST'])
def init_database():
    """Initialize database with default data"""
    try:
        # Create tables
        db.create_all()
        
        # Check if admin user already exists
        admin_user = Usuario.query.filter_by(email='admin@movaly.com').first()
        if not admin_user:
            # Create admin user
            admin_user = Usuario(
                nome='Administrador Principal',
                email='admin@movaly.com',
                senha_hash=generate_password_hash('admin123'),
                perfil=UserRole.ADMIN_PAI,
                status=UserStatus.ATIVO
            )
            db.session.add(admin_user)
            db.session.commit()
            
            # Create default condominium
            condominio = Condominio(
                nome='Condomínio Exemplo',
                endereco='Rua das Flores, 123',
                cep='12345-678',
                admin_filho_id=admin_user.id
            )
            db.session.add(condominio)
            db.session.commit()
            
            # Create sample units
            for i in range(1, 11):
                unidade = Unidade(
                    condominio_id=condominio.id,
                    torre='A',
                    numero_apartamento=f'{i:02d}',
                    fracao_ideal=0.1
                )
                db.session.add(unidade)
            
            db.session.commit()
        
        return jsonify({'message': 'Database initialized successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Assembleia Routes
@app.route('/api/assembleias', methods=['GET'])
@require_auth
def listar_assembleias():
    user = get_current_user()
    
    condominio_id = request.args.get('condominio_id', type=int)
    status = request.args.get('status')
    skip = request.args.get('skip', 0, type=int)
    limit = request.args.get('limit', 100, type=int)
    
    query = Assembleia.query
    
    if condominio_id:
        query = query.filter(Assembleia.condominio_id == condominio_id)
    
    if status:
        query = query.filter(Assembleia.status == AssembleiaStatus(status))
    
    if user.perfil == UserRole.ADMIN_FILHO:
        query = query.join(Condominio).filter(Condominio.admin_filho_id == user.id)
    
    total = query.count()
    assembleias = query.offset(skip).limit(limit).all()
    
    assembleias_data = []
    for assembleia in assembleias:
        assembleias_data.append({
            'id': assembleia.id,
            'condominio_id': assembleia.condominio_id,
            'titulo': assembleia.titulo,
            'tipo': assembleia.tipo.value,
            'data_agendamento': assembleia.data_agendamento.isoformat(),
            'data_inicio': assembleia.data_inicio.isoformat() if assembleia.data_inicio else None,
            'data_fim': assembleia.data_fim.isoformat() if assembleia.data_fim else None,
            'status': assembleia.status.value,
            'link_publico': assembleia.link_publico,
            'quorum_minimo': float(assembleia.quorum_minimo),
            'quorum_atual': float(assembleia.quorum_atual),
            'local': assembleia.local,
            'observacoes': assembleia.observacoes,
            'ata_gerada': assembleia.ata_gerada,
            'created_at': assembleia.created_at.isoformat(),
            'updated_at': assembleia.updated_at.isoformat() if assembleia.updated_at else None
        })
    
    return jsonify({
        'assembleias': assembleias_data,
        'total': total
    })

@app.route('/api/assembleias', methods=['POST'])
@require_auth
def criar_assembleia():
    user = get_current_user()
    data = request.get_json()
    
    # Verificar se o condomínio existe e se o usuário tem permissão
    condominio = Condominio.query.get(data.get('condominio_id'))
    if not condominio:
        return jsonify({'detail': 'Condomínio não encontrado'}), 404
    
    if user.perfil not in [UserRole.ADMIN_PAI, UserRole.ADMIN_FILHO] or \
       (user.perfil == UserRole.ADMIN_FILHO and condominio.admin_filho_id != user.id):
        return jsonify({'detail': 'Sem permissão para criar assembleia neste condomínio'}), 403
    
    # Gerar link público único
    link_publico = f"assembleia-{uuid.uuid4().hex[:8]}"
    
    assembleia = Assembleia(
        condominio_id=data.get('condominio_id'),
        titulo=data.get('titulo'),
        tipo=AssembleiaTipo(data.get('tipo')),
        data_agendamento=datetime.fromisoformat(data.get('data_agendamento').replace('Z', '+00:00')),
        quorum_minimo=data.get('quorum_minimo', 50.0),
        local=data.get('local'),
        observacoes=data.get('observacoes'),
        link_publico=link_publico
    )
    
    db.session.add(assembleia)
    db.session.commit()
    
    return jsonify({
        'id': assembleia.id,
        'condominio_id': assembleia.condominio_id,
        'titulo': assembleia.titulo,
        'tipo': assembleia.tipo.value,
        'data_agendamento': assembleia.data_agendamento.isoformat(),
        'status': assembleia.status.value,
        'link_publico': assembleia.link_publico,
        'quorum_minimo': float(assembleia.quorum_minimo),
        'quorum_atual': float(assembleia.quorum_atual),
        'local': assembleia.local,
        'observacoes': assembleia.observacoes,
        'ata_gerada': assembleia.ata_gerada,
        'created_at': assembleia.created_at.isoformat()
    })

@app.route('/api/assembleias/<int:assembleia_id>', methods=['GET'])
@require_auth
def obter_assembleia(assembleia_id):
    assembleia = Assembleia.query.get_or_404(assembleia_id)
    
    return jsonify({
        'id': assembleia.id,
        'condominio_id': assembleia.condominio_id,
        'titulo': assembleia.titulo,
        'tipo': assembleia.tipo.value,
        'data_agendamento': assembleia.data_agendamento.isoformat(),
        'data_inicio': assembleia.data_inicio.isoformat() if assembleia.data_inicio else None,
        'data_fim': assembleia.data_fim.isoformat() if assembleia.data_fim else None,
        'status': assembleia.status.value,
        'link_publico': assembleia.link_publico,
        'quorum_minimo': float(assembleia.quorum_minimo),
        'quorum_atual': float(assembleia.quorum_atual),
        'local': assembleia.local,
        'observacoes': assembleia.observacoes,
        'ata_gerada': assembleia.ata_gerada,
        'created_at': assembleia.created_at.isoformat(),
        'updated_at': assembleia.updated_at.isoformat() if assembleia.updated_at else None
    })

@app.route('/api/assembleias/<int:assembleia_id>/iniciar', methods=['PUT'])
@require_auth
def iniciar_assembleia(assembleia_id):
    assembleia = Assembleia.query.get_or_404(assembleia_id)
    
    if assembleia.status != AssembleiaStatus.AGENDADA:
        return jsonify({'detail': 'Assembleia não pode ser iniciada'}), 400
    
    assembleia.status = AssembleiaStatus.EM_ANDAMENTO
    assembleia.data_inicio = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Assembleia iniciada com sucesso',
        'assembleia': {
            'id': assembleia.id,
            'status': assembleia.status.value,
            'data_inicio': assembleia.data_inicio.isoformat()
        }
    })

@app.route('/api/assembleias/<int:assembleia_id>/finalizar', methods=['PUT'])
@require_auth
def finalizar_assembleia(assembleia_id):
    assembleia = Assembleia.query.get_or_404(assembleia_id)
    
    if assembleia.status != AssembleiaStatus.EM_ANDAMENTO:
        return jsonify({'detail': 'Assembleia não está em andamento'}), 400
    
    # Fechar todas as votações abertas
    votacoes_abertas = Votacao.query.join(PautaAssembleia).filter(
        PautaAssembleia.assembleia_id == assembleia_id,
        Votacao.status == VotacaoStatus.ABERTA
    ).all()
    
    for votacao in votacoes_abertas:
        votacao.status = VotacaoStatus.FECHADA
        votacao.data_fechamento = datetime.utcnow()
    
    assembleia.status = AssembleiaStatus.FINALIZADA
    assembleia.data_fim = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Assembleia finalizada com sucesso',
        'assembleia': {
            'id': assembleia.id,
            'status': assembleia.status.value,
            'data_fim': assembleia.data_fim.isoformat()
        }
    })

@app.route('/api/assembleias/<int:assembleia_id>/procuracoes', methods=['GET'])
@require_auth
def listar_procuracoes(assembleia_id):
    status = request.args.get('status')
    
    query = Procuracao.query.filter(Procuracao.assembleia_id == assembleia_id)
    
    if status:
        query = query.filter(Procuracao.status == ProcuracaoStatus(status))
    
    procuracoes = query.all()
    
    procuracoes_data = []
    for procuracao in procuracoes:
        procuracoes_data.append({
            'id': procuracao.id,
            'assembleia_id': procuracao.assembleia_id,
            'outorgante_id': procuracao.outorgante_id,
            'procurador_id': procuracao.procurador_id,
            'status': procuracao.status.value,
            'pautas_permitidas': procuracao.pautas_permitidas,
            'data_validade': procuracao.data_validade.isoformat() if procuracao.data_validade else None,
            'documento_url': procuracao.documento_url,
            'motivo_rejeicao': procuracao.motivo_rejeicao,
            'aprovada_por': procuracao.aprovada_por,
            'data_aprovacao': procuracao.data_aprovacao.isoformat() if procuracao.data_aprovacao else None,
            'created_at': procuracao.created_at.isoformat(),
            'updated_at': procuracao.updated_at.isoformat() if procuracao.updated_at else None
        })
    
    return jsonify({
        'procuracoes': procuracoes_data,
        'total': len(procuracoes_data)
    })

@app.route('/api/assembleias/procuracoes/<int:procuracao_id>/aprovar', methods=['PUT'])
@require_auth
def aprovar_procuracao(procuracao_id):
    user = get_current_user()
    procuracao = Procuracao.query.get_or_404(procuracao_id)
    
    if procuracao.status != ProcuracaoStatus.PENDENTE:
        return jsonify({'detail': 'Procuração não está pendente'}), 400
    
    procuracao.status = ProcuracaoStatus.APROVADA
    procuracao.aprovada_por = user.id
    procuracao.data_aprovacao = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Procuração aprovada com sucesso',
        'procuracao': {
            'id': procuracao.id,
            'status': procuracao.status.value,
            'aprovada_por': procuracao.aprovada_por,
            'data_aprovacao': procuracao.data_aprovacao.isoformat()
        }
    })

@app.route('/api/assembleias/procuracoes/<int:procuracao_id>/rejeitar', methods=['PUT'])
@require_auth
def rejeitar_procuracao(procuracao_id):
    user = get_current_user()
    motivo = request.args.get('motivo', '')
    procuracao = Procuracao.query.get_or_404(procuracao_id)
    
    if procuracao.status != ProcuracaoStatus.PENDENTE:
        return jsonify({'detail': 'Procuração não está pendente'}), 400
    
    procuracao.status = ProcuracaoStatus.REJEITADA
    procuracao.motivo_rejeicao = motivo
    procuracao.aprovada_por = user.id
    procuracao.data_aprovacao = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Procuração rejeitada com sucesso',
        'procuracao': {
            'id': procuracao.id,
            'status': procuracao.status.value,
            'motivo_rejeicao': procuracao.motivo_rejeicao,
            'aprovada_por': procuracao.aprovada_por,
            'data_aprovacao': procuracao.data_aprovacao.isoformat()
        }
    })

# Sorteio Routes (basic implementation)
@app.route('/api/sorteios', methods=['GET'])
@require_auth
def listar_sorteios():
    user = get_current_user()
    
    query = Sorteio.query
    
    if user.perfil == UserRole.ADMIN_FILHO:
        query = query.join(Condominio).filter(Condominio.admin_filho_id == user.id)
    
    sorteios = query.all()
    
    sorteios_data = []
    for sorteio in sorteios:
        sorteios_data.append({
            'id': sorteio.id,
            'condominio_id': sorteio.condominio_id,
            'titulo': sorteio.titulo,
            'tipo_sorteio': sorteio.tipo_sorteio.value,
            'data_agendamento': sorteio.data_agendamento.isoformat() if sorteio.data_agendamento else None,
            'status': sorteio.status.value,
            'link_publico': sorteio.link_publico,
            'video_gravacao_url': sorteio.video_gravacao_url,
            'created_at': sorteio.created_at.isoformat(),
            'updated_at': sorteio.updated_at.isoformat() if sorteio.updated_at else None
        })
    
    return jsonify({
        'sorteios': sorteios_data,
        'total': len(sorteios_data)
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

