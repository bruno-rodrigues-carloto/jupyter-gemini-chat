# jupyter-gemini-chat

Chat flutuante do Gemini para Jupyter Notebook / JupyterLab que lê automaticamente código, tabelas, erros e gráficos PNG do seu notebook.

## Instalação

```bash 
pip install git+[https://github.com/SEU_USUARIO/jupyter-gemini-chat.git](https://github.com/SEU_USUARIO/jupyter-gemini-chat.git)
```

## Como usar

É preciso que você faça/tenha conta no Google AI Studio e use a chave definida para você.

```python
from gemini_chat import iniciar_chat

iniciar_chat(api_key="SUA_CHAVE_DO_GOOGLE_AI_STUDIO")
```

