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

## Comandos e marcações

### `/lembrar`: guardar uma anotação

**Onde:** na caixa de texto do chat.

```text
/lembrar a variável-alvo é Attrition_Flag
```

O chat responde `Anotado em meu_notebook_memoria.md.` sem chamar o Gemini. A anotação passa a ser enviada junto com as próximas perguntas, mesmo depois de reiniciar o kernel:

```text
Qual é a variável-alvo?
```

Escreva o texto na mesma linha, depois de um espaço. Para corrigir ou apagar, edite o arquivo `_memoria.md`.

### `# fixar`: priorizar uma célula

**Onde:** em qualquer linha de uma célula do notebook.

```python
# fixar
META_INADIMPLENCIA = 0.06
base = pd.read_csv("dados.csv")
```

Use em definições importantes, como carga dos dados, metas e funções. Só faz diferença quando o notebook não cabe inteiro no limite. Salve o notebook depois de marcar.

### Citar células na pergunta

**Onde:** na caixa de texto do chat.

```text
Explique a célula 3
Compare as células 5 a 8
Revise as células 2, 4 e 7
```

O número é a **posição da célula no notebook**, começando em 1 e contando também as de Markdown. Não é o número de execução `In [ ]`.

### Citar variáveis e funções

Escreva o nome exatamente como está no código, respeitando maiúsculas e minúsculas:

```text
Como o df_clientes foi tratado?
```

A célula que cria `df_clientes` ganha prioridade.

### Conferir o que foi enviado

Cada resposta termina com uma linha como esta:

```text
Contexto: células 1–3, 8 (de 20).
```

Se uma célula importante ficou de fora, cite-a na pergunta, use `# fixar` ou aumente `max_caracteres`.

## Como o contexto é escolhido

O `contexto.py` relê o notebook salvo a cada pergunta. Se couber no limite, envia todas as células. Se não, prioriza células fixadas, citadas, que criam variáveis citadas, com erro, parecidas com a pergunta e recentes, junto com aquelas das quais dependem. Um mapa do notebook também é enviado. A resposta mostra quais células foram usadas.

## Memória do estudo

A memória fica em `<notebook>_memoria.md`, na pasta do notebook. Ela recebe as anotações feitas com `/lembrar` e, quando a conversa passa de 10 perguntas, um resumo das mais antigas. Pode ser editada ou apagada. São enviados ao Google os últimos 12 mil caracteres. Adicione `*_memoria.md` ao `.gitignore`.

## Parâmetros

| Parâmetro | Padrão | Descrição |
|---|---|---|
| `api_key` | `GEMINI_API_KEY` ou prompt | Chave da API |
| `notebook` | `None` | Notebook `.ipynb`; se omitido, escolhe o `.ipynb` mais recentemente modificado na pasta atual |
| `model` | `gemini-3.5-flash-lite` | Identificador do modelo Gemini; escolha um modelo habilitado no seu projeto Google |
| `max_celulas` | `500` | Número máximo de células enviadas na íntegra |
| `max_caracteres` | `400000` | Limite de texto do contexto; as células menos relevantes ficam de fora |
| `max_imagens` | `3` | Número máximo de gráficos PNG recentes |
| `incluir_imagens` | `True` | Habilita a opção de enviar gráficos PNG |

## Cuidados de segurança e privacidade

Esta biblioteca é um projeto de estudo, sem garantias para uso corporativo. Revise o notebook antes de perguntar e desmarque "Incluir gráficos PNG recentes" se não quiser enviar imagens.

## Limitações

A detecção automática escolhe o `.ipynb` modificado mais recentemente na pasta atual; prefira informar `notebook`. Salve o notebook antes de consultar. Cada célula e cada saída têm limite de 20.000 caracteres. Contextos maiores consomem mais tokens e cota. Acima de 10 perguntas, as mais antigas são resumidas na memória. Para fechar a janela do chat, use `parar_chat()`.

## Licença

MIT. Consulte o arquivo `LICENSE`.
