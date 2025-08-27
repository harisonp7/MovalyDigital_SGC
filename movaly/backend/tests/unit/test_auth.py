# -*- coding: utf-8 -*-
"""
Testes Unitários - Módulo de Autenticação
=========================================

Este arquivo contém todos os testes unitários para o módulo de autenticação
do sistema Movaly. Os testes cobrem funcionalidades críticas como:

- Criação e validação de tokens JWT
- Hash e verificação de senhas
- Validação de usuários
- Controle de acesso baseado em roles
- Expiração de tokens
- Segurança de autenticação

Padrões de Teste:
- Cobertura mínima de 80% do código
- Testes de casos de sucesso e falha
- Validação de segurança
- Performance de autenticação
- Casos extremos e edge cases

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

import pytest
from datetime import datetime, timedelta
from jose import jwt, JWTError
import bcrypt
from unittest.mock import patch, MagicMock

# Imports do sistema
from auth import (
    create_access_token,
    verify_token,
    get_password_hash,
    verify_password,
    get_current_user,
    authenticate_user,
    check_user_permissions
)
from schemas import User, TokenData

# ===============================
# TESTES DE CRIAÇÃO DE TOKEN JWT
# ===============================

class TestTokenCreation:
    """
    Classe de testes para criação e validação de tokens JWT.
    
    Esta classe testa todas as funcionalidades relacionadas à criação,
    validação e manipulação de tokens JWT no sistema de autenticação.
    """
    
    def test_create_access_token_success(self):
        """
        Testa a criação bem-sucedida de um token de acesso JWT.
        
        Cenário: Usuário válido solicita token de acesso
        Resultado Esperado: Token JWT válido é criado com dados corretos
        
        Validações:
        - Token é uma string não vazia
        - Token pode ser decodificado
        - Dados do usuário estão presentes no token
        - Expiração está configurada corretamente
        """
        # Arrange - Preparar dados de teste
        user_data = {
            "sub": "test@movaly.com",
            "user_id": 1,
            "role": "sindico",
            "name": "Usuário Teste"
        }
        expires_delta = timedelta(hours=1)
        
        # Act - Executar função testada
        token = create_access_token(data=user_data, expires_delta=expires_delta)
        
        # Assert - Validar resultados
        assert isinstance(token, str), "Token deve ser uma string"
        assert len(token) > 0, "Token não pode estar vazio"
        
        # Decodificar token para validar conteúdo
        decoded_token = jwt.decode(
            token, 
            "your-secret-key",  # Usar a mesma chave do sistema
            algorithms=["HS256"]
        )
        
        # Validar dados do usuário no token
        assert decoded_token["sub"] == user_data["sub"], "Email do usuário deve estar no token"
        assert decoded_token["user_id"] == user_data["user_id"], "ID do usuário deve estar no token"
        assert decoded_token["role"] == user_data["role"], "Role do usuário deve estar no token"
        
        # Validar expiração
        exp_timestamp = decoded_token["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        expected_exp = datetime.utcnow() + expires_delta
        
        # Permitir diferença de até 5 segundos devido ao tempo de processamento
        time_diff = abs((exp_datetime - expected_exp).total_seconds())
        assert time_diff <= 5, "Expiração do token deve estar correta"
    
    def test_create_access_token_default_expiration(self):
        """
        Testa criação de token com expiração padrão.
        
        Cenário: Token criado sem especificar tempo de expiração
        Resultado Esperado: Token usa expiração padrão do sistema
        """
        # Arrange
        user_data = {"sub": "test@movaly.com", "user_id": 1}
        
        # Act
        token = create_access_token(data=user_data)
        
        # Assert
        assert isinstance(token, str), "Token deve ser criado mesmo sem expiração específica"
        
        # Validar que token tem expiração padrão (15 minutos)
        decoded_token = jwt.decode(token, "your-secret-key", algorithms=["HS256"])
        exp_timestamp = decoded_token["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)
        expected_exp = datetime.utcnow() + timedelta(minutes=15)
        
        time_diff = abs((exp_datetime - expected_exp).total_seconds())
        assert time_diff <= 60, "Expiração padrão deve ser 15 minutos"
    
    def test_create_access_token_empty_data(self):
        """
        Testa criação de token com dados vazios.
        
        Cenário: Tentativa de criar token sem dados de usuário
        Resultado Esperado: Token é criado mas sem dados específicos
        """
        # Arrange
        empty_data = {}
        
        # Act
        token = create_access_token(data=empty_data)
        
        # Assert
        assert isinstance(token, str), "Token deve ser criado mesmo com dados vazios"
        
        decoded_token = jwt.decode(token, "your-secret-key", algorithms=["HS256"])
        assert "exp" in decoded_token, "Token deve ter expiração mesmo com dados vazios"
    
    def test_create_access_token_invalid_expiration(self):
        """
        Testa criação de token com expiração inválida.
        
        Cenário: Expiração negativa ou inválida
        Resultado Esperado: Sistema deve lidar graciosamente
        """
        # Arrange
        user_data = {"sub": "test@movaly.com"}
        invalid_expires = timedelta(seconds=-1)  # Expiração no passado
        
        # Act & Assert
        # Sistema deve criar token mesmo com expiração inválida
        token = create_access_token(data=user_data, expires_delta=invalid_expires)
        assert isinstance(token, str), "Sistema deve lidar com expiração inválida"

# ===============================
# TESTES DE VALIDAÇÃO DE TOKEN
# ===============================

class TestTokenValidation:
    """
    Classe de testes para validação de tokens JWT.
    
    Testa cenários de validação de tokens, incluindo tokens válidos,
    expirados, malformados e com dados inválidos.
    """
    
    def test_verify_token_valid(self):
        """
        Testa validação de token JWT válido.
        
        Cenário: Token válido e não expirado
        Resultado Esperado: Token é validado com sucesso
        """
        # Arrange - Criar token válido
        user_data = {
            "sub": "test@movaly.com",
            "user_id": 1,
            "role": "sindico"
        }
        token = create_access_token(data=user_data, expires_delta=timedelta(hours=1))
        
        # Act - Validar token
        token_data = verify_token(token)
        
        # Assert - Validar resultado
        assert isinstance(token_data, TokenData), "Deve retornar objeto TokenData"
        assert token_data.email == user_data["sub"], "Email deve ser extraído corretamente"
        assert token_data.user_id == user_data["user_id"], "User ID deve ser extraído corretamente"
        assert token_data.role == user_data["role"], "Role deve ser extraído corretamente"
    
    def test_verify_token_expired(self):
        """
        Testa validação de token expirado.
        
        Cenário: Token válido mas expirado
        Resultado Esperado: Exceção de token expirado
        """
        # Arrange - Criar token expirado
        user_data = {"sub": "test@movaly.com", "user_id": 1}
        expired_token = create_access_token(
            data=user_data, 
            expires_delta=timedelta(seconds=-1)  # Expirado
        )
        
        # Act & Assert - Validar que exceção é lançada
        with pytest.raises(JWTError):
            verify_token(expired_token)
    
    def test_verify_token_invalid_format(self):
        """
        Testa validação de token com formato inválido.
        
        Cenário: Token malformado ou corrompido
        Resultado Esperado: Exceção de token inválido
        """
        # Arrange - Tokens inválidos
        invalid_tokens = [
            "token.invalido.formato",
            "Bearer token-sem-pontos",
            "",
            None,
            "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.invalid.signature"
        ]
        
        # Act & Assert - Cada token inválido deve gerar exceção
        for invalid_token in invalid_tokens:
            with pytest.raises((JWTError, AttributeError, TypeError)):
                verify_token(invalid_token)
    
    def test_verify_token_wrong_secret(self):
        """
        Testa validação de token com chave secreta incorreta.
        
        Cenário: Token criado com chave diferente
        Resultado Esperado: Exceção de assinatura inválida
        """
        # Arrange - Criar token com chave diferente
        user_data = {"sub": "test@movaly.com"}
        
        # Simular token criado com chave diferente
        wrong_secret_token = jwt.encode(
            user_data, 
            "wrong-secret-key", 
            algorithm="HS256"
        )
        
        # Act & Assert
        with pytest.raises(JWTError):
            verify_token(wrong_secret_token)

# ===============================
# TESTES DE HASH DE SENHA
# ===============================

class TestPasswordHashing:
    """
    Classe de testes para hash e verificação de senhas.
    
    Testa funcionalidades de segurança relacionadas ao armazenamento
    e verificação de senhas usando bcrypt.
    """
    
    def test_get_password_hash_success(self):
        """
        Testa criação de hash de senha.
        
        Cenário: Senha válida fornecida
        Resultado Esperado: Hash bcrypt válido é gerado
        """
        # Arrange
        password = "senha123"
        
        # Act
        password_hash = get_password_hash(password)
        
        # Assert
        assert isinstance(password_hash, str), "Hash deve ser uma string"
        assert len(password_hash) > 0, "Hash não pode estar vazio"
        assert password_hash.startswith("$2b$"), "Hash deve usar formato bcrypt"
        assert password_hash != password, "Hash deve ser diferente da senha original"
    
    def test_get_password_hash_different_passwords(self):
        """
        Testa que senhas diferentes geram hashes diferentes.
        
        Cenário: Duas senhas diferentes
        Resultado Esperado: Hashes diferentes são gerados
        """
        # Arrange
        password1 = "senha123"
        password2 = "senha456"
        
        # Act
        hash1 = get_password_hash(password1)
        hash2 = get_password_hash(password2)
        
        # Assert
        assert hash1 != hash2, "Senhas diferentes devem gerar hashes diferentes"
    
    def test_get_password_hash_same_password_different_hashes(self):
        """
        Testa que a mesma senha gera hashes diferentes (salt).
        
        Cenário: Mesma senha processada duas vezes
        Resultado Esperado: Hashes diferentes devido ao salt
        """
        # Arrange
        password = "senha123"
        
        # Act
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Assert
        assert hash1 != hash2, "Mesma senha deve gerar hashes diferentes devido ao salt"
    
    def test_verify_password_correct(self):
        """
        Testa verificação de senha correta.
        
        Cenário: Senha original e hash correspondente
        Resultado Esperado: Verificação retorna True
        """
        # Arrange
        password = "senha123"
        password_hash = get_password_hash(password)
        
        # Act
        is_valid = verify_password(password, password_hash)
        
        # Assert
        assert is_valid is True, "Senha correta deve ser validada"
    
    def test_verify_password_incorrect(self):
        """
        Testa verificação de senha incorreta.
        
        Cenário: Senha diferente da original
        Resultado Esperado: Verificação retorna False
        """
        # Arrange
        correct_password = "senha123"
        wrong_password = "senha456"
        password_hash = get_password_hash(correct_password)
        
        # Act
        is_valid = verify_password(wrong_password, password_hash)
        
        # Assert
        assert is_valid is False, "Senha incorreta deve ser rejeitada"
    
    def test_verify_password_empty_inputs(self):
        """
        Testa verificação com entradas vazias.
        
        Cenário: Senha ou hash vazios
        Resultado Esperado: Verificação retorna False ou gera exceção
        """
        # Arrange
        password = "senha123"
        password_hash = get_password_hash(password)
        
        # Act & Assert - Diferentes combinações de entradas vazias
        assert verify_password("", password_hash) is False, "Senha vazia deve ser rejeitada"
        
        with pytest.raises((ValueError, TypeError)):
            verify_password(password, "")
        
        with pytest.raises((ValueError, TypeError)):
            verify_password("", "")

# ===============================
# TESTES DE AUTENTICAÇÃO DE USUÁRIO
# ===============================

class TestUserAuthentication:
    """
    Classe de testes para autenticação completa de usuários.
    
    Testa o fluxo completo de autenticação, incluindo validação
    de credenciais, criação de sessão e controle de acesso.
    """
    
    @pytest.fixture
    def mock_user(self):
        """Fixture para usuário mock."""
        return User(
            id=1,
            email="test@movaly.com",
            hashed_password=get_password_hash("senha123"),
            name="Usuário Teste",
            role="sindico",
            is_active=True
        )
    
    def test_authenticate_user_success(self, mock_user):
        """
        Testa autenticação bem-sucedida de usuário.
        
        Cenário: Credenciais válidas fornecidas
        Resultado Esperado: Usuário é autenticado com sucesso
        """
        # Arrange
        email = "test@movaly.com"
        password = "senha123"
        
        # Mock da consulta ao banco de dados
        with patch('auth.get_user_by_email') as mock_get_user:
            mock_get_user.return_value = mock_user
            
            # Act
            authenticated_user = authenticate_user(email, password)
            
            # Assert
            assert authenticated_user is not None, "Usuário deve ser autenticado"
            assert authenticated_user.email == email, "Email deve corresponder"
            assert authenticated_user.id == mock_user.id, "ID deve corresponder"
    
    def test_authenticate_user_wrong_password(self, mock_user):
        """
        Testa autenticação com senha incorreta.
        
        Cenário: Email válido mas senha incorreta
        Resultado Esperado: Autenticação falha
        """
        # Arrange
        email = "test@movaly.com"
        wrong_password = "senhaerrada"
        
        # Mock da consulta ao banco de dados
        with patch('auth.get_user_by_email') as mock_get_user:
            mock_get_user.return_value = mock_user
            
            # Act
            authenticated_user = authenticate_user(email, wrong_password)
            
            # Assert
            assert authenticated_user is None, "Autenticação deve falhar com senha incorreta"
    
    def test_authenticate_user_not_found(self):
        """
        Testa autenticação com usuário inexistente.
        
        Cenário: Email não cadastrado no sistema
        Resultado Esperado: Autenticação falha
        """
        # Arrange
        email = "inexistente@movaly.com"
        password = "senha123"
        
        # Mock da consulta ao banco de dados
        with patch('auth.get_user_by_email') as mock_get_user:
            mock_get_user.return_value = None
            
            # Act
            authenticated_user = authenticate_user(email, password)
            
            # Assert
            assert authenticated_user is None, "Autenticação deve falhar para usuário inexistente"
    
    def test_authenticate_user_inactive(self, mock_user):
        """
        Testa autenticação com usuário inativo.
        
        Cenário: Usuário válido mas desativado
        Resultado Esperado: Autenticação falha
        """
        # Arrange
        email = "test@movaly.com"
        password = "senha123"
        mock_user.is_active = False  # Usuário inativo
        
        # Mock da consulta ao banco de dados
        with patch('auth.get_user_by_email') as mock_get_user:
            mock_get_user.return_value = mock_user
            
            # Act
            authenticated_user = authenticate_user(email, password)
            
            # Assert
            assert authenticated_user is None, "Usuário inativo não deve ser autenticado"

# ===============================
# TESTES DE CONTROLE DE ACESSO
# ===============================

class TestAccessControl:
    """
    Classe de testes para controle de acesso baseado em roles.
    
    Testa funcionalidades de autorização e controle de permissões
    baseado nos diferentes papéis de usuário no sistema.
    """
    
    def test_check_user_permissions_sindico(self):
        """
        Testa permissões de usuário síndico.
        
        Cenário: Usuário com role 'sindico'
        Resultado Esperado: Acesso total ao sistema
        """
        # Arrange
        user_role = "sindico"
        required_permission = "manage_condominio"
        
        # Act
        has_permission = check_user_permissions(user_role, required_permission)
        
        # Assert
        assert has_permission is True, "Síndico deve ter todas as permissões"
    
    def test_check_user_permissions_morador(self):
        """
        Testa permissões de usuário morador.
        
        Cenário: Usuário com role 'morador'
        Resultado Esperado: Acesso limitado a funcionalidades básicas
        """
        # Arrange
        user_role = "morador"
        
        # Act & Assert - Permissões que morador deve ter
        assert check_user_permissions(user_role, "view_assembleia") is True
        assert check_user_permissions(user_role, "participate_voting") is True
        
        # Permissões que morador não deve ter
        assert check_user_permissions(user_role, "manage_condominio") is False
        assert check_user_permissions(user_role, "manage_users") is False
    
    def test_check_user_permissions_tecnico(self):
        """
        Testa permissões de usuário técnico.
        
        Cenário: Usuário com role 'tecnico'
        Resultado Esperado: Acesso a funcionalidades técnicas específicas
        """
        # Arrange
        user_role = "tecnico"
        
        # Act & Assert - Permissões que técnico deve ter
        assert check_user_permissions(user_role, "manage_chamados") is True
        assert check_user_permissions(user_role, "view_technical_data") is True
        
        # Permissões que técnico não deve ter
        assert check_user_permissions(user_role, "manage_financial") is False
        assert check_user_permissions(user_role, "manage_assembleia") is False
    
    def test_check_user_permissions_invalid_role(self):
        """
        Testa permissões com role inválido.
        
        Cenário: Role não reconhecido pelo sistema
        Resultado Esperado: Acesso negado para todas as permissões
        """
        # Arrange
        invalid_role = "role_inexistente"
        permission = "any_permission"
        
        # Act
        has_permission = check_user_permissions(invalid_role, permission)
        
        # Assert
        assert has_permission is False, "Role inválido não deve ter permissões"

# ===============================
# TESTES DE PERFORMANCE
# ===============================

class TestAuthenticationPerformance:
    """
    Classe de testes de performance para autenticação.
    
    Valida que operações de autenticação estão dentro dos
    limites de performance aceitáveis para produção.
    """
    
    def test_token_creation_performance(self):
        """
        Testa performance de criação de token.
        
        Cenário: Múltiplas criações de token
        Resultado Esperado: Tempo de resposta dentro do limite
        """
        import time
        
        # Arrange
        user_data = {"sub": "test@movaly.com", "user_id": 1}
        iterations = 100
        
        # Act - Medir tempo de múltiplas criações
        start_time = time.time()
        
        for _ in range(iterations):
            create_access_token(data=user_data)
        
        end_time = time.time()
        total_time = (end_time - start_time) * 1000  # Converter para ms
        avg_time = total_time / iterations
        
        # Assert - Tempo médio deve ser menor que 10ms
        assert avg_time < 10, f"Criação de token muito lenta: {avg_time:.2f}ms"
    
    def test_password_hashing_performance(self):
        """
        Testa performance de hash de senha.
        
        Cenário: Múltiplos hashes de senha
        Resultado Esperado: Tempo aceitável para segurança
        """
        import time
        
        # Arrange
        password = "senha123"
        iterations = 10  # Menos iterações pois bcrypt é intencionalmente lento
        
        # Act - Medir tempo de múltiplos hashes
        start_time = time.time()
        
        for _ in range(iterations):
            get_password_hash(password)
        
        end_time = time.time()
        total_time = (end_time - start_time) * 1000  # Converter para ms
        avg_time = total_time / iterations
        
        # Assert - Tempo médio deve ser menor que 500ms (bcrypt é lento por design)
        assert avg_time < 500, f"Hash de senha muito lento: {avg_time:.2f}ms"
    
    def test_token_validation_performance(self):
        """
        Testa performance de validação de token.
        
        Cenário: Múltiplas validações de token
        Resultado Esperado: Validação rápida para não impactar requests
        """
        import time
        
        # Arrange
        user_data = {"sub": "test@movaly.com", "user_id": 1}
        token = create_access_token(data=user_data)
        iterations = 100
        
        # Act - Medir tempo de múltiplas validações
        start_time = time.time()
        
        for _ in range(iterations):
            verify_token(token)
        
        end_time = time.time()
        total_time = (end_time - start_time) * 1000  # Converter para ms
        avg_time = total_time / iterations
        
        # Assert - Tempo médio deve ser menor que 5ms
        assert avg_time < 5, f"Validação de token muito lenta: {avg_time:.2f}ms"

# ===============================
# TESTES DE SEGURANÇA
# ===============================

class TestAuthenticationSecurity:
    """
    Classe de testes de segurança para autenticação.
    
    Valida aspectos de segurança críticos do sistema de
    autenticação, incluindo resistência a ataques.
    """
    
    def test_password_hash_uniqueness(self):
        """
        Testa unicidade de hashes de senha.
        
        Cenário: Mesma senha processada múltiplas vezes
        Resultado Esperado: Hashes únicos devido ao salt
        """
        # Arrange
        password = "senha123"
        iterations = 10
        
        # Act - Gerar múltiplos hashes
        hashes = [get_password_hash(password) for _ in range(iterations)]
        
        # Assert - Todos os hashes devem ser únicos
        unique_hashes = set(hashes)
        assert len(unique_hashes) == iterations, "Todos os hashes devem ser únicos"
    
    def test_token_tampering_detection(self):
        """
        Testa detecção de adulteração de token.
        
        Cenário: Token modificado maliciosamente
        Resultado Esperado: Validação falha
        """
        # Arrange - Criar token válido
        user_data = {"sub": "test@movaly.com", "user_id": 1}
        valid_token = create_access_token(data=user_data)
        
        # Modificar token (simular adulteração)
        tampered_token = valid_token[:-5] + "XXXXX"
        
        # Act & Assert - Token adulterado deve ser rejeitado
        with pytest.raises(JWTError):
            verify_token(tampered_token)
    
    def test_sensitive_data_not_in_token(self):
        """
        Testa que dados sensíveis não são incluídos no token.
        
        Cenário: Token criado com dados de usuário
        Resultado Esperado: Senha e outros dados sensíveis não estão no token
        """
        # Arrange
        user_data = {
            "sub": "test@movaly.com",
            "user_id": 1,
            "password": "senha123",  # Dado sensível que não deve estar no token
            "hashed_password": "hash123"  # Dado sensível que não deve estar no token
        }
        
        # Act
        token = create_access_token(data=user_data)
        decoded_token = jwt.decode(token, "your-secret-key", algorithms=["HS256"])
        
        # Assert - Dados sensíveis não devem estar no token
        assert "password" not in decoded_token, "Senha não deve estar no token"
        assert "hashed_password" not in decoded_token, "Hash da senha não deve estar no token"
        
        # Dados não sensíveis devem estar presentes
        assert "sub" in decoded_token, "Email deve estar no token"
        assert "user_id" in decoded_token, "ID do usuário deve estar no token"

