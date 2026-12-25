# jupyter-gemini-chat

Pensando em quem gosta de ter o Jupyter localmente para estudar dados e analytics, construí uma biblioteca que ativa um Chat flutuante do Gemini que lê automaticamente código, tabelas, erros e gráficos PNG do seu notebook, para ter um assistente auxiliando em insights, análises, orientações e ensinos sem precisar abrir uma aba com GPT, Gemini, Claude etc.

Então, o foco é para Jupyter/Notebook que roda localmente, não em nuvem.

## Instalação

**Com Git instalado:**
```bash
pip install git+https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat.git
```

**Sem Git instalado (via `.zip`):**
```bash
pip install https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat/archive/refs/heads/main.zip
```

> **Dica:** se for instalar dentro de uma célula do Jupyter, adicione `%` na frente do comando (ex.: `%pip install ...`).

## Como usar

É preciso que você tenha uma conta no [Google AI Studio](https://aistudio.google.com/) e utilize a sua própria chave de API gratuita.

```python
from gemini_chat import iniciar_chat

iniciar_chat(api_key="SUA_CHAVE_DO_GOOGLE_AI_STUDIO")
```

### Detecção automática do notebook

Você **não precisa informar o nome do notebook**: por padrão, o chat detecta automaticamente o arquivo `.ipynb` modificado mais recentemente na pasta atual.

Caso tenha vários notebooks na mesma pasta e queira escolher um específico, passe o parâmetro `notebook`:

```python
iniciar_chat(api_key="SUA_CHAVE_DO_GOOGLE_AI_STUDIO", notebook="meu_notebook.ipynb")
```

> **Dica:** lembre de apertar `Ctrl+S` após executar novas células ou gerar novos gráficos para que o chat leia a versão mais recente do arquivo `.ipynb`.

## Parâmetros opcionais

| Parâmetro | Padrão | Descrição |
| :--- | :--- | :--- |
| `api_key` | `GEMINI_API_KEY` (env) | Sua chave de API do Google AI Studio |
| `notebook` | `None` (automático) | Caminho de um `.ipynb` específico |
| `model` | `"gemini-3.5-flash-lite"` | Modelo do Gemini utilizado |
| `max_celulas` | `15` | Quantidade de células recentes enviadas como contexto |
| `max_imagens` | `3` | Quantidade de gráficos PNG recentes enviados |

Exemplo para economizar cota da API em notebooks muito longos:

```python
iniciar_chat(api_key="SUA_CHAVE_DO_GOOGLE_AI_STUDIO", max_celulas=5, max_imagens=1)
```
