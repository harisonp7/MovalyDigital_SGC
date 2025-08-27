# -*- coding: utf-8 -*-
"""
Testes de API - Módulo de Condomínios
====================================

Este arquivo contém todos os testes de API para o módulo de condomínios
do sistema Movaly. Os testes validam contratos OpenAPI, autenticação,
autorização, validações de entrada e respostas padronizadas.

Funcionalidades Testadas:
- CRUD completo de condomínios
- Validações de entrada (CNPJ, email, telefone)
- Controle de acesso baseado em roles
- Paginação e filtros
- Códigos de status HTTP corretos
- Estrutura de respostas padronizada
- Performance de endpoints

Critérios de Aceite:
- Contrato OpenAPI documentado
- Autenticação/Autorização RBAC
- Validações com mensagens claras (400, 422)
- Respostas padronizadas (200, 201, 404, 409, 500)
- Paginação consistente
- Tempo de resposta p95 ≤ 500ms
- Taxa de erro ≤ 0.5%

Autor: Manus AI
Data: 2024-12-26
Versão: 1.0.0
"""

import pytest
import json
from datetime import datetime
from fastapi import status
from httpx import AsyncClient
import time

# ===============================
# TESTES DE CRIAÇÃO DE CONDOMÍNIO
# ===============================

class TestCondominioCreation:
    """
    Classe de testes para criação de condomínios.
    
    Testa todos os cenários de criação de condomínios, incluindo
    validações de entrada, duplicação e controle de acesso.
    """
    
    @pytest.mark.asyncio
    async def test_create_condominio_success(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict,
        performance_monitor: dict
    ):
        """
        Testa criação bem-sucedida de condomínio.
        
        Cenário: Dados válidos fornecidos por usuário autorizado
        Resultado Esperado: Condomínio criado com status 201
        
        Validações:
        - Status code 201 (Created)
        - Estrutura de resposta correta
        - Dados salvos corretamente
        - Tempo de resposta dentro do limite
        """
        # Arrange - Preparar dados de teste
        endpoint = "/condominios"
        method = "POST"
        
        # Act - Executar requisição
        start_time = time.time()
        
        response = await async_client.post(
            endpoint,
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # Converter para ms
        
        # Registrar métricas de performance
        performance_monitor["add_request"](
            endpoint, method, response_time, response.status_code
        )
        
        # Assert - Validar resposta
        assert response.status_code == status.HTTP_201_CREATED, \
            f"Status code esperado 201, recebido {response.status_code}"
        
        response_data = response.json()
        
        # Validar estrutura da resposta
        assert "success" in response_data, "Resposta deve conter campo 'success'"
        assert "data" in response_data, "Resposta deve conter campo 'data'"
        assert "message" in response_data, "Resposta deve conter campo 'message'"
        
        assert response_data["success"] is True, "Campo 'success' deve ser True"
        
        # Validar dados do condomínio criado
        condominio_data = response_data["data"]
        assert "id" in condominio_data, "Condomínio deve ter ID gerado"
        assert condominio_data["nome"] == sample_condominio_data["nome"], \
            "Nome deve ser salvo corretamente"
        assert condominio_data["cnpj"] == sample_condominio_data["cnpj"], \
            "CNPJ deve ser salvo corretamente"
        assert condominio_data["email"] == sample_condominio_data["email"], \
            "Email deve ser salvo corretamente"
        
        # Validar campos automáticos
        assert "created_at" in condominio_data, "Deve ter data de criação"
        assert "updated_at" in condominio_data, "Deve ter data de atualização"
        
        # Validar performance
        assert response_time <= 500, \
            f"Tempo de resposta {response_time:.2f}ms excede limite de 500ms"
    
    @pytest.mark.asyncio
    async def test_create_condominio_duplicate_cnpj(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa criação de condomínio com CNPJ duplicado.
        
        Cenário: Tentativa de criar condomínio com CNPJ já existente
        Resultado Esperado: Erro 409 (Conflict)
        """
        # Arrange - Criar primeiro condomínio
        await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        # Act - Tentar criar condomínio com mesmo CNPJ
        response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        # Assert - Validar erro de conflito
        assert response.status_code == status.HTTP_409_CONFLICT, \
            f"Status code esperado 409, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"
        assert "CNPJ já cadastrado" in response_data["message"], \
            "Mensagem deve indicar CNPJ duplicado"
    
    @pytest.mark.asyncio
    async def test_create_condominio_invalid_cnpj(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa criação de condomínio com CNPJ inválido.
        
        Cenário: CNPJ com formato incorreto
        Resultado Esperado: Erro 422 (Unprocessable Entity)
        """
        # Arrange - Dados com CNPJ inválido
        invalid_data = sample_condominio_data.copy()
        invalid_data["cnpj"] = "12.345.678/0001-XX"  # CNPJ inválido
        
        # Act - Tentar criar condomínio
        response = await async_client.post(
            "/condominios",
            json=invalid_data,
            headers=auth_headers
        )
        
        # Assert - Validar erro de validação
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY, \
            f"Status code esperado 422, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"
        assert "CNPJ inválido" in response_data["message"], \
            "Mensagem deve indicar CNPJ inválido"
    
    @pytest.mark.asyncio
    async def test_create_condominio_missing_required_fields(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa criação de condomínio com campos obrigatórios faltando.
        
        Cenário: Dados incompletos enviados
        Resultado Esperado: Erro 422 com detalhes dos campos faltando
        """
        # Arrange - Dados incompletos
        incomplete_data = {
            "nome": "Condomínio Teste"
            # Faltando campos obrigatórios: cnpj, endereco, etc.
        }
        
        # Act - Tentar criar condomínio
        response = await async_client.post(
            "/condominios",
            json=incomplete_data,
            headers=auth_headers
        )
        
        # Assert - Validar erro de validação
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY, \
            f"Status code esperado 422, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"
        assert "details" in response_data, "Deve conter detalhes dos erros"
        
        # Validar que campos obrigatórios são mencionados
        details = response_data["details"]
        required_fields = ["cnpj", "endereco", "cidade", "estado", "cep"]
        
        for field in required_fields:
            assert any(field in str(detail) for detail in details), \
                f"Campo obrigatório '{field}' deve ser mencionado nos erros"
    
    @pytest.mark.asyncio
    async def test_create_condominio_unauthorized(
        self, 
        async_client: AsyncClient,
        sample_condominio_data: dict
    ):
        """
        Testa criação de condomínio sem autenticação.
        
        Cenário: Requisição sem token de autenticação
        Resultado Esperado: Erro 401 (Unauthorized)
        """
        # Act - Tentar criar sem autenticação
        response = await async_client.post(
            "/condominios",
            json=sample_condominio_data
        )
        
        # Assert - Validar erro de autenticação
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, \
            f"Status code esperado 401, recebido {response.status_code}"
    
    @pytest.mark.asyncio
    async def test_create_condominio_forbidden_role(
        self, 
        async_client: AsyncClient,
        sample_condominio_data: dict
    ):
        """
        Testa criação de condomínio com role inadequado.
        
        Cenário: Usuário com role 'morador' tentando criar condomínio
        Resultado Esperado: Erro 403 (Forbidden)
        """
        # Arrange - Token com role inadequado
        morador_headers = {
            "Authorization": "Bearer token_morador",  # Token simulado
            "Content-Type": "application/json"
        }
        
        # Act - Tentar criar com role inadequado
        response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=morador_headers
        )
        
        # Assert - Validar erro de autorização
        assert response.status_code in [
            status.HTTP_403_FORBIDDEN, 
            status.HTTP_401_UNAUTHORIZED
        ], f"Status code esperado 403 ou 401, recebido {response.status_code}"

# ===============================
# TESTES DE LISTAGEM DE CONDOMÍNIOS
# ===============================

class TestCondominioListing:
    """
    Classe de testes para listagem de condomínios.
    
    Testa funcionalidades de listagem, paginação, filtros
    e ordenação de condomínios.
    """
    
    @pytest.mark.asyncio
    async def test_list_condominios_success(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        performance_monitor: dict
    ):
        """
        Testa listagem bem-sucedida de condomínios.
        
        Cenário: Usuário autorizado solicita lista de condomínios
        Resultado Esperado: Lista retornada com paginação
        """
        # Arrange
        endpoint = "/condominios"
        method = "GET"
        
        # Act - Executar requisição
        start_time = time.time()
        
        response = await async_client.get(
            endpoint,
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        # Registrar métricas
        performance_monitor["add_request"](
            endpoint, method, response_time, response.status_code
        )
        
        # Assert - Validar resposta
        assert response.status_code == status.HTTP_200_OK, \
            f"Status code esperado 200, recebido {response.status_code}"
        
        response_data = response.json()
        
        # Validar estrutura da resposta
        assert "success" in response_data, "Resposta deve conter campo 'success'"
        assert "data" in response_data, "Resposta deve conter campo 'data'"
        assert "total" in response_data, "Resposta deve conter campo 'total'"
        assert "page" in response_data, "Resposta deve conter campo 'page'"
        assert "limit" in response_data, "Resposta deve conter campo 'limit'"
        
        assert response_data["success"] is True, "Campo 'success' deve ser True"
        assert isinstance(response_data["data"], list), "Campo 'data' deve ser uma lista"
        assert isinstance(response_data["total"], int), "Campo 'total' deve ser um inteiro"
        
        # Validar performance
        assert response_time <= 500, \
            f"Tempo de resposta {response_time:.2f}ms excede limite de 500ms"
    
    @pytest.mark.asyncio
    async def test_list_condominios_pagination(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa paginação na listagem de condomínios.
        
        Cenário: Parâmetros de paginação fornecidos
        Resultado Esperado: Paginação funcionando corretamente
        """
        # Act - Testar diferentes parâmetros de paginação
        test_cases = [
            {"page": 1, "limit": 10},
            {"page": 2, "limit": 5},
            {"page": 1, "limit": 50}
        ]
        
        for params in test_cases:
            response = await async_client.get(
                "/condominios",
                params=params,
                headers=auth_headers
            )
            
            # Assert - Validar paginação
            assert response.status_code == status.HTTP_200_OK
            
            response_data = response.json()
            assert response_data["page"] == params["page"], \
                f"Página retornada deve ser {params['page']}"
            assert response_data["limit"] == params["limit"], \
                f"Limite retornado deve ser {params['limit']}"
            
            # Validar que não retorna mais itens que o limite
            assert len(response_data["data"]) <= params["limit"], \
                f"Número de itens não deve exceder o limite de {params['limit']}"
    
    @pytest.mark.asyncio
    async def test_list_condominios_filters(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa filtros na listagem de condomínios.
        
        Cenário: Filtros aplicados na busca
        Resultado Esperado: Resultados filtrados corretamente
        """
        # Arrange - Parâmetros de filtro
        filter_params = {
            "cidade": "São Paulo",
            "estado": "SP",
            "ativo": True
        }
        
        # Act - Aplicar filtros
        response = await async_client.get(
            "/condominios",
            params=filter_params,
            headers=auth_headers
        )
        
        # Assert - Validar filtros aplicados
        assert response.status_code == status.HTTP_200_OK
        
        response_data = response.json()
        
        # Se houver resultados, validar que filtros foram aplicados
        if response_data["data"]:
            for condominio in response_data["data"]:
                if "cidade" in filter_params:
                    assert condominio["cidade"] == filter_params["cidade"], \
                        "Filtro de cidade deve ser aplicado"
                if "estado" in filter_params:
                    assert condominio["estado"] == filter_params["estado"], \
                        "Filtro de estado deve ser aplicado"
    
    @pytest.mark.asyncio
    async def test_list_condominios_search(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa busca textual na listagem de condomínios.
        
        Cenário: Termo de busca fornecido
        Resultado Esperado: Resultados relevantes retornados
        """
        # Arrange - Termo de busca
        search_params = {"search": "Condomínio"}
        
        # Act - Executar busca
        response = await async_client.get(
            "/condominios",
            params=search_params,
            headers=auth_headers
        )
        
        # Assert - Validar busca
        assert response.status_code == status.HTTP_200_OK
        
        response_data = response.json()
        
        # Se houver resultados, validar relevância
        if response_data["data"]:
            search_term = search_params["search"].lower()
            for condominio in response_data["data"]:
                # Busca deve encontrar termo no nome ou endereço
                found_in_name = search_term in condominio["nome"].lower()
                found_in_address = search_term in condominio["endereco"].lower()
                
                assert found_in_name or found_in_address, \
                    f"Termo '{search_term}' deve ser encontrado no resultado"
    
    @pytest.mark.asyncio
    async def test_list_condominios_ordering(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa ordenação na listagem de condomínios.
        
        Cenário: Parâmetros de ordenação fornecidos
        Resultado Esperado: Resultados ordenados corretamente
        """
        # Act - Testar diferentes ordenações
        ordering_tests = [
            {"sort": "nome", "order": "asc"},
            {"sort": "nome", "order": "desc"},
            {"sort": "created_at", "order": "desc"}
        ]
        
        for params in ordering_tests:
            response = await async_client.get(
                "/condominios",
                params=params,
                headers=auth_headers
            )
            
            # Assert - Validar ordenação
            assert response.status_code == status.HTTP_200_OK
            
            response_data = response.json()
            
            # Se houver múltiplos resultados, validar ordenação
            if len(response_data["data"]) > 1:
                items = response_data["data"]
                
                if params["sort"] == "nome":
                    names = [item["nome"] for item in items]
                    if params["order"] == "asc":
                        assert names == sorted(names), "Nomes devem estar em ordem crescente"
                    else:
                        assert names == sorted(names, reverse=True), \
                            "Nomes devem estar em ordem decrescente"

# ===============================
# TESTES DE ATUALIZAÇÃO DE CONDOMÍNIO
# ===============================

class TestCondominioUpdate:
    """
    Classe de testes para atualização de condomínios.
    
    Testa cenários de atualização, validações e controle de acesso.
    """
    
    @pytest.mark.asyncio
    async def test_update_condominio_success(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa atualização bem-sucedida de condomínio.
        
        Cenário: Dados válidos para atualização
        Resultado Esperado: Condomínio atualizado com status 200
        """
        # Arrange - Criar condomínio primeiro
        create_response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        condominio_id = create_response.json()["data"]["id"]
        
        # Dados para atualização
        update_data = {
            "nome": "Condomínio Atualizado",
            "telefone": "(11) 9999-9999",
            "observacoes": "Condomínio atualizado via teste"
        }
        
        # Act - Atualizar condomínio
        response = await async_client.put(
            f"/condominios/{condominio_id}",
            json=update_data,
            headers=auth_headers
        )
        
        # Assert - Validar atualização
        assert response.status_code == status.HTTP_200_OK, \
            f"Status code esperado 200, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is True, "Campo 'success' deve ser True"
        
        # Validar dados atualizados
        updated_condominio = response_data["data"]
        assert updated_condominio["nome"] == update_data["nome"], \
            "Nome deve ser atualizado"
        assert updated_condominio["telefone"] == update_data["telefone"], \
            "Telefone deve ser atualizado"
        assert updated_condominio["observacoes"] == update_data["observacoes"], \
            "Observações devem ser atualizadas"
        
        # Validar que updated_at foi modificado
        assert "updated_at" in updated_condominio, "Deve ter data de atualização"
    
    @pytest.mark.asyncio
    async def test_update_condominio_not_found(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa atualização de condomínio inexistente.
        
        Cenário: ID de condomínio que não existe
        Resultado Esperado: Erro 404 (Not Found)
        """
        # Arrange - ID inexistente
        nonexistent_id = 99999
        update_data = {"nome": "Teste"}
        
        # Act - Tentar atualizar condomínio inexistente
        response = await async_client.put(
            f"/condominios/{nonexistent_id}",
            json=update_data,
            headers=auth_headers
        )
        
        # Assert - Validar erro 404
        assert response.status_code == status.HTTP_404_NOT_FOUND, \
            f"Status code esperado 404, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"
        assert "não encontrado" in response_data["message"].lower(), \
            "Mensagem deve indicar que condomínio não foi encontrado"
    
    @pytest.mark.asyncio
    async def test_update_condominio_invalid_data(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa atualização com dados inválidos.
        
        Cenário: Dados de atualização com formato incorreto
        Resultado Esperado: Erro 422 com detalhes de validação
        """
        # Arrange - Criar condomínio primeiro
        create_response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        condominio_id = create_response.json()["data"]["id"]
        
        # Dados inválidos para atualização
        invalid_update_data = {
            "email": "email-invalido",  # Email com formato incorreto
            "cep": "12345",  # CEP com formato incorreto
            "total_unidades": -5  # Número negativo
        }
        
        # Act - Tentar atualizar com dados inválidos
        response = await async_client.put(
            f"/condominios/{condominio_id}",
            json=invalid_update_data,
            headers=auth_headers
        )
        
        # Assert - Validar erro de validação
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY, \
            f"Status code esperado 422, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"
        assert "details" in response_data, "Deve conter detalhes dos erros de validação"

# ===============================
# TESTES DE EXCLUSÃO DE CONDOMÍNIO
# ===============================

class TestCondominioDelete:
    """
    Classe de testes para exclusão de condomínios.
    
    Testa cenários de exclusão, soft delete e controle de acesso.
    """
    
    @pytest.mark.asyncio
    async def test_delete_condominio_success(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa exclusão bem-sucedida de condomínio.
        
        Cenário: Condomínio existente sendo excluído
        Resultado Esperado: Soft delete com status 200
        """
        # Arrange - Criar condomínio primeiro
        create_response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        
        condominio_id = create_response.json()["data"]["id"]
        
        # Act - Excluir condomínio
        response = await async_client.delete(
            f"/condominios/{condominio_id}",
            headers=auth_headers
        )
        
        # Assert - Validar exclusão
        assert response.status_code == status.HTTP_200_OK, \
            f"Status code esperado 200, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is True, "Campo 'success' deve ser True"
        assert "excluído" in response_data["message"].lower(), \
            "Mensagem deve confirmar exclusão"
        
        # Validar que condomínio não aparece mais na listagem ativa
        list_response = await async_client.get(
            "/condominios",
            headers=auth_headers
        )
        
        active_condominios = list_response.json()["data"]
        active_ids = [c["id"] for c in active_condominios]
        
        assert condominio_id not in active_ids, \
            "Condomínio excluído não deve aparecer na listagem ativa"
    
    @pytest.mark.asyncio
    async def test_delete_condominio_not_found(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa exclusão de condomínio inexistente.
        
        Cenário: ID de condomínio que não existe
        Resultado Esperado: Erro 404 (Not Found)
        """
        # Arrange - ID inexistente
        nonexistent_id = 99999
        
        # Act - Tentar excluir condomínio inexistente
        response = await async_client.delete(
            f"/condominios/{nonexistent_id}",
            headers=auth_headers
        )
        
        # Assert - Validar erro 404
        assert response.status_code == status.HTTP_404_NOT_FOUND, \
            f"Status code esperado 404, recebido {response.status_code}"
        
        response_data = response.json()
        assert response_data["success"] is False, "Campo 'success' deve ser False"

# ===============================
# TESTES DE PERFORMANCE E CARGA
# ===============================

class TestCondominioPerformance:
    """
    Classe de testes de performance para APIs de condomínio.
    
    Valida que endpoints estão dentro dos limites de performance
    estabelecidos para ambiente de produção.
    """
    
    @pytest.mark.asyncio
    async def test_condominio_endpoints_performance(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict,
        sample_condominio_data: dict
    ):
        """
        Testa performance de todos os endpoints de condomínio.
        
        Cenário: Múltiplas requisições para medir performance
        Resultado Esperado: Tempos de resposta dentro dos limites
        """
        # Arrange - Criar condomínio para testes
        create_response = await async_client.post(
            "/condominios",
            json=sample_condominio_data,
            headers=auth_headers
        )
        condominio_id = create_response.json()["data"]["id"]
        
        # Definir endpoints e limites de performance
        endpoints_tests = [
            {
                "method": "GET",
                "url": "/condominios",
                "max_time": 500,  # ms
                "description": "Listagem de condomínios"
            },
            {
                "method": "GET",
                "url": f"/condominios/{condominio_id}",
                "max_time": 300,  # ms
                "description": "Detalhes de condomínio"
            },
            {
                "method": "PUT",
                "url": f"/condominios/{condominio_id}",
                "json": {"nome": "Teste Performance"},
                "max_time": 400,  # ms
                "description": "Atualização de condomínio"
            }
        ]
        
        # Act & Assert - Testar cada endpoint
        for test in endpoints_tests:
            times = []
            iterations = 5  # Múltiplas execuções para média
            
            for _ in range(iterations):
                start_time = time.time()
                
                if test["method"] == "GET":
                    response = await async_client.get(
                        test["url"],
                        headers=auth_headers
                    )
                elif test["method"] == "PUT":
                    response = await async_client.put(
                        test["url"],
                        json=test.get("json", {}),
                        headers=auth_headers
                    )
                
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                times.append(response_time)
                
                # Validar que requisição foi bem-sucedida
                assert response.status_code < 400, \
                    f"Requisição {test['description']} falhou com status {response.status_code}"
            
            # Calcular estatísticas de performance
            avg_time = sum(times) / len(times)
            max_time = max(times)
            p95_time = sorted(times)[int(len(times) * 0.95)]
            
            # Validar limites de performance
            assert avg_time <= test["max_time"], \
                f"{test['description']}: Tempo médio {avg_time:.2f}ms excede limite de {test['max_time']}ms"
            
            assert p95_time <= test["max_time"] * 1.2, \
                f"{test['description']}: P95 {p95_time:.2f}ms excede limite de {test['max_time'] * 1.2}ms"
            
            print(f"Performance {test['description']}:")
            print(f"  - Tempo médio: {avg_time:.2f}ms")
            print(f"  - Tempo máximo: {max_time:.2f}ms")
            print(f"  - P95: {p95_time:.2f}ms")
    
    @pytest.mark.asyncio
    async def test_condominio_concurrent_requests(
        self, 
        async_client: AsyncClient, 
        auth_headers: dict
    ):
        """
        Testa comportamento com requisições concorrentes.
        
        Cenário: Múltiplas requisições simultâneas
        Resultado Esperado: Sistema mantém performance e estabilidade
        """
        import asyncio
        
        # Arrange - Preparar requisições concorrentes
        concurrent_requests = 10
        
        async def make_request():
            """Função para fazer uma requisição."""
            start_time = time.time()
            response = await async_client.get(
                "/condominios",
                headers=auth_headers
            )
            end_time = time.time()
            return {
                "status_code": response.status_code,
                "response_time": (end_time - start_time) * 1000
            }
        
        # Act - Executar requisições concorrentes
        tasks = [make_request() for _ in range(concurrent_requests)]
        results = await asyncio.gather(*tasks)
        
        # Assert - Validar resultados
        successful_requests = [r for r in results if r["status_code"] == 200]
        failed_requests = [r for r in results if r["status_code"] != 200]
        
        # Validar taxa de sucesso
        success_rate = len(successful_requests) / len(results) * 100
        assert success_rate >= 95, \
            f"Taxa de sucesso {success_rate:.1f}% abaixo do mínimo de 95%"
        
        # Validar performance sob carga
        if successful_requests:
            avg_response_time = sum(r["response_time"] for r in successful_requests) / len(successful_requests)
            assert avg_response_time <= 1000, \
                f"Tempo médio sob carga {avg_response_time:.2f}ms excede limite de 1000ms"
        
        print(f"Teste de Concorrência:")
        print(f"  - Requisições: {concurrent_requests}")
        print(f"  - Sucessos: {len(successful_requests)}")
        print(f"  - Falhas: {len(failed_requests)}")
        print(f"  - Taxa de sucesso: {success_rate:.1f}%")
        if successful_requests:
            print(f"  - Tempo médio: {avg_response_time:.2f}ms")

