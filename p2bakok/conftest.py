import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Força a variável de ambiente para o banco de teste antes de importar o app
TEST_DATABASE_URL = "postgresql://postgres:postgres@localhost:5433/ecommerce_test"
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from main import app, Base, get_db

# Configura o engine para o banco de testes
engine_test = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

@pytest.fixture(scope="function")
def client():
    """
    Cria as tabelas antes do teste, substitui a dependência de banco de dados do app,
    fornece o TestClient e dropa todas as tabelas após o término do teste (Teardown).
    """
    Base.metadata.create_all(bind=engine_test)
    
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
            
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine_test)

@pytest.fixture(scope="function")
def produto_existente(client):
    """Fixture auxiliar que insere um produto inicial válido no banco."""
    payload = {"nome": "Teclado Mecânico", "preco": 349.90, "estoque": 15, "ativo": True}
    response = client.post("/produtos", json=payload)
    return response.json()