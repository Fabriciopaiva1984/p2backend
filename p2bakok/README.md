# API de Gerenciamento de Produtos - E-commerce

Esta API foi desenvolvida em FastAPI com persistência via SQLAlchemy ORM rodando sobre uma infraestrutura PostgreSQL em containers Docker, e totalmente testada utilizando Pytest.

## 1. Como subir o banco de dados de teste (Docker)

Certifique-se de ter o Docker e o Docker Compose instalados em sua máquina. Para iniciar os serviços de banco de dados, execute no terminal raiz do projeto:

```bash
docker-compose up -d