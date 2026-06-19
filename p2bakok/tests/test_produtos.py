import pytest

# 1. Listar produtos quando o banco está vazio
def test_listar_produtos_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

# 2. Criar produto e verificar persistência no banco
def test_criar_produto_sucesso(client):
    payload = {"nome": "Mouse Gamer", "preco": 199.90, "estoque": 50, "ativo": True}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    
    data = response.json()
    assert "id" in data
    assert data["nome"] == payload["nome"]
    assert data["preco"] == payload["preco"]

# 3. Criar produto e verificar que aparece na listagem
def test_produto_aparece_na_listagem(client):
    payload = {"nome": "Monitor 144Hz", "preco": 1200.00, "estoque": 10}
    client.post("/produtos", json=payload)
    
    response = client.get("/produtos")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["nome"] == "Monitor 144Hz"

# 4. Buscar produto por id — caso de sucesso
def test_buscar_produto_por_id_sucesso(client, produto_existente):
    prod_id = produto_existente["id"]
    response = client.get(f"/produtos/{prod_id}")
    assert response.status_code == 200
    assert response.json()["nome"] == produto_existente["nome"]

# 5. Buscar produto com id inexistente — deve retornar 404
def test_buscar_produto_id_inexistente(client):
    response = client.get("/produtos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Produto não encontrado"

# 6. Deletar produto — deve retornar 204
def test_deletar_produto_sucesso(client, produto_existente):
    prod_id = produto_existente["id"]
    response = client.delete(f"/produtos/{prod_id}")
    assert response.status_code == 204

# 7. Deletar produto e confirmar remoção com GET subsequente
def test_deletar_e_confirmar_remocao(client, produto_existente):
    prod_id = produto_existente["id"]
    
    # Deleta
    delete_res = client.delete(f"/produtos/{prod_id}")
    assert delete_res.status_code == 204
    
    # Confirma sumiço
    get_res = client.get(f"/produtos/{prod_id}")
    assert get_res.status_code == 404

# 8. Deletar produto inexistente — deve retornar 404
def test_deletar_produto_inexistente(client):
    response = client.delete("/produtos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Produto não encontrado"

# 9. Teste parametrizado cobrindo payloads inválidos (status 422)
@pytest.mark.parametrize(
    "payload_invalido",
    [
        {"nome": "", "preco": 50.0},          # Nome vazio
        {"nome": "  ", "preco": 50.0},        # Nome apenas com espaços
        {"nome": "Celular", "preco": 0.0},     # Preço igual a zero
        {"nome": "Celular", "preco": -10.50},  # Preço negativo
        {"preco": 100.0}                      # Falta o campo obrigatório nome
    ]
)
def test_criar_produto_payload_invalido(client, payload_invalido):
    response = client.post("/produtos", json=payload_invalido)
    assert response.status_code == 422

# 10 e 11. Testes que validam que o banco está isolado entre execuções
def test_isolamento_banco_parte_1(client):
    # Insere um item temporário
    payload = {"nome": "Item Isolado A", "preco": 10.0}
    client.post("/produtos", json=payload)
    
    response = client.get("/produtos")
    assert len(response.json()) == 1

def test_isolamento_banco_parte_2(client):
    # Como a fixture recria o banco a cada função de teste, 
    # o 'Item Isolado A' criado no teste anterior não pode existir aqui.
    response = client.get("/produtos")
    assert len(response.json()) == 0