# Inventory Analysis API - Stockpile Challenge 📦

Este projeto é uma implementação de um desafio técnico real de uma entrevista para Desenvolvedor Sênior (vaga internacional). O objetivo é processar movimentações de estoque via CSV e retornar um sumário consolidado de inventário e anomalias.

## 🚀 O Desafio
A API deve receber um arquivo `.csv` (delimitado por `;`) contendo movimentações de entrada (`in`) e saída (`out`) de produtos, calculando o saldo final e identificando:
- **Estoque Atual:** Saldo consolidado por produto.
- **Estoque Baixo:** Produtos com menos de 10 unidades.
- **Anomalias:** Movimentações que resultem em estoque negativo ou dados inválidos (como erros de tipagem).

## 🛠️ Tecnologias Utilizadas
- **Python 3.12+**
- **FastAPI:** Framework moderno e de alta performance.
- **uv:** Gerenciador de pacotes e ambientes Python extremamente rápido escrito em Rust.
- **CSV & Codecs:** Para processamento eficiente de arquivos em stream, otimizando o uso de memória RAM.
- **Logging:** Persistência de logs de erro em arquivo para auditoria de falhas no processamento.

## 💡 Decisões de Arquitetura (Diferenciais)
- **Complexidade O(N):** O processamento é feito em uma única iteração sobre o arquivo, garantindo escalabilidade.
- **Memory Efficiency:** O arquivo não é carregado inteiramente na memória; os bytes são decodificados em tempo de execução via `SpooledTemporaryFile`.
- **Resiliência e Observabilidade:** Implementação de tratamento de exceções (`ValueError` e genéricos) que não interrompem o fluxo principal. Os erros de parsing são registrados em um arquivo `error_logs.log` com timestamp e detalhes da linha.

## 🛠️ Como Executar com `uv`

Este projeto utiliza o [uv](https://github.com/astral-sh/uv) para gerenciamento de dependências.

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/gustavo/api_challenge.git
   cd api_challenge
    ```
2. **Crie o ambiente virtual e instale as dependências:**
   ```bash
    uv venv
    source .venv/bin/activate  # No Windows: .venv\Scripts\activate
    uv pip install fastapi uvicorn python-multipart
    ```
3. **Rode o servidor:**
    ```bash
    uvicorn main:app --reload
    ```

## 📬 Testando a API

Envie um POST para `/analysis-inventory` via **Postman/Insomnia** usando *form-data* com a chave file selecionando seu arquivo CSV.

Exemplo de arquivo CSV:

    timestamp;product_id;product_name;type;quantity
    1774560007;A1;Widget_1;in;10
    1774560010;B1;Widget_2;out;15
    1774560019;B2;Widget_3;out;15
    1774560026;B1;Widget_2;in;20
    1774560007;C1;Widget_1;in;10
    1774560010;D1;Widget_2;out;15
    1774560019;D2;Widget_3;out;15
    1774560026;D1;Widget_2;in;15
    invalid_row;F6;Broken;;

Exemplo de estrutura de resposta:

    {
        "stock": [
            {
                "product_id": "A1",
                "product_name": "Widget_1",
                "quantity": 10
            },
            {
                "product_id": "C1",
                "product_name": "Widget_1",
                "quantity": 10
            }
        ],
        "low_stock": [
            {
                "product_id": "B1",
                "product_name": "Widget_2",
                "quantity": 5
            },
            {
                "product_id": "D1",
                "product_name": "Widget_2",
                "quantity": 0
            }
        ],
        "annomalies": [
            {
                "product_id": "B2",
                "product_name": "Widget_3",
                "quantity": -15,
                "message": "Stock went negative"
            },
            {
                "product_id": "D2",
                "product_name": "Widget_3",
                "quantity": -15,
                "message": "Stock went negative"
            }
        ]
    }