# jupyter-gemini-chat

Chat flutuante do Gemini para Jupyter Notebook local, com leitura de código, saídas textuais e gráficos PNG recentes.

## Requisitos

- Python 3.10 ou superior
- Jupyter Notebook ou JupyterLab executado localmente
- Chave de API do Google AI Studio

## Instalação

Com Git:

```bash
%pip install git+https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat.git
```

Sem Git, usando o ZIP:

```bash
%pip install https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat/archive/refs/heads/main.zip
```

O `pip` instala automaticamente as dependências declaradas no `pyproject.toml`.

## Uso

Prefira configurar a chave em uma variável de ambiente chamada `GEMINI_API_KEY`. Alternativamente, omita `api_key` e a biblioteca solicitará a chave com entrada oculta.

```python
from gemini_chat import iniciar_chat, parar_chat

iniciar_chat()
```

Ou indique um notebook específico:

```python
iniciar_chat(notebook="meu_notebook.ipynb")
```

Também é possível configurar o modelo e o tamanho do contexto:

```python
iniciar_chat(
    notebook="meu_notebook.ipynb",
    model="gemini-4-hydrogen",
    max_celulas=10,
    max_imagens=2,
)
```

Encerre o servidor local:

```python
parar_chat()
```

## Parâmetros

| Parâmetro | Padrão | Descrição |
|---|---|---|
| `api_key` | `GEMINI_API_KEY` ou prompt | Chave da API |
| `notebook` | `None` | Notebook `.ipynb`; se omitido, escolhe o `.ipynb` mais recentemente modificado na pasta atual |
| `model` | `gemini-4-hydrogen` | Identificador do modelo Gemini; escolha um modelo habilitado no seu projeto Google |
| `max_celulas` | `15` | Número máximo de células recentes incluídas no contexto |
| `max_imagens` | `3` | Número máximo de gráficos PNG recentes |
| `incluir_imagens` | `True` | Habilita a opção de enviar gráficos PNG |

## Cuidados de segurança e privacidade

O envio do conteúdo do notebook é realizado conforme a interação do usuário com o assistente. Por isso, evite compartilhar informações confidenciais ou dados sensíveis.

## Limitações

A detecção automática escolhe o arquivo `.ipynb` mais recentemente modificado na pasta atual. Salve o notebook antes de consultar para que as alterações mais recentes estejam no arquivo. O contexto é limitado e pode não conter todas as células.

## Licença

MIT. Consulte o arquivo `LICENSE`.
