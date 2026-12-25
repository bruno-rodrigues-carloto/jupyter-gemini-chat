# jupyter-gemini-chat

Chat flutuante do Gemini para Jupyter Notebook / JupyterLab que lê automaticamente código, tabelas, erros e gráficos PNG do seu notebook.

## Instalação

**Pelo terminal (com Git instalado):**
```bash
pip install git+[https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat.git](https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat.git)
```

**Sem Git instalado (via `.zip`):**
```bash
pip install [https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat/archive/refs/heads/main.zip](https://github.com/bruno-rodrigues-carloto/jupyter-gemini-chat/archive/refs/heads/main.zip)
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
