# jupyter-gemini-chat

Chat flutuante do Gemini para Jupyter Notebook local, com leitura de código, saídas textuais e gráficos PNG recentes.

> **⚠️ Projeto para estudo. Não use em ambiente corporativo. Não coloque dados sensíveis.**
>
> Ao enviar uma pergunta, o código, as saídas e os gráficos do notebook são enviados ao Google. **Não coloque dados sensíveis, pessoais, de clientes, senhas ou chaves no notebook.** O mascaramento de segredos cobre apenas alguns padrões suficientes para estudo com dados Kaggle por exemplo. No plano gratuito da API Gemini, o conteúdo pode ser usado pelo Google e lido por revisores humanos; consulte os [termos](https://ai.google.dev/gemini-api/terms).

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
    model="gemini-3.5-flash-lite",
    max_celulas=100,
    max_imagens=2,
    max_caracteres=600_000,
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
| `model` | `gemini-3.5-flash-lite` | Identificador do modelo Gemini; escolha um modelo habilitado no seu projeto Google |
| `max_celulas` | `50` | Número máximo de células recentes no contexto (até 500) |
| `max_caracteres` | `400000` | Limite de texto do contexto; as células mais antigas saem primeiro |
| `max_imagens` | `3` | Número máximo de gráficos PNG recentes |
| `incluir_imagens` | `True` | Habilita a opção de enviar gráficos PNG |

## Cuidados de segurança e privacidade

Esta biblioteca é um projeto de estudo, sem garantias para uso corporativo. Revise o notebook antes de perguntar e desmarque "Incluir gráficos PNG recentes" se não quiser enviar imagens.

## Limitações

A detecção automática escolhe o `.ipynb` modificado mais recentemente na pasta atual; prefira informar `notebook`. Salve o notebook antes de consultar. Cada célula e cada saída têm limite de 20.000 caracteres. Contextos maiores consomem mais tokens e cota. O histórico guarda as últimas 10 perguntas e respostas.

## Licença

MIT. Consulte o arquivo `LICENSE`.
