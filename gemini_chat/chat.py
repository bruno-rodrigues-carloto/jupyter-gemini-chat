import base64
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from google import genai
from google.genai import types
from IPython.display import HTML, display

_gem_server = None
_gem_client = None
_gem_chat = None


def _encontrar_notebook(notebook_path=None):
    """Retorna o caminho informado ou o arquivo .ipynb modificado mais recentemente."""
    if notebook_path:
        return notebook_path
    ipynbs = [f for f in os.listdir(".") if f.endswith(".ipynb")]
    if not ipynbs:
        return None
    return max(ipynbs, key=os.path.getmtime)


def _ler_contexto(notebook_path, max_celulas=15, max_imagens=3):
    """Lê código, saídas em texto e gráficos PNG salvos no arquivo .ipynb."""
    if not notebook_path or not os.path.exists(notebook_path):
        return f"[Notebook '{notebook_path}' não encontrado em {os.getcwd()}]", []

    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = json.load(f)

    textos = []
    imagens = []

    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        num = cell.get("execution_count")
        codigo = "".join(cell.get("source", []))
        if not codigo.strip():
            continue

        bloco = f"--- Célula [{num}] ---\n```python\n{codigo}\n```"
        for out in cell.get("outputs", []):
            if "text" in out:
                bloco += "\nSaída: " + "".join(out["text"])[:800]
            if out.get("output_type") == "error":
                bloco += "\nERRO: " + "\n".join(out.get("traceback", []))[:1000]
            data = out.get("data", {})
            if "text/plain" in data:
                bloco += "\nRetorno: " + "".join(data["text/plain"])[:600]
            if "image/png" in data:
                img_b64 = data["image/png"]
                if isinstance(img_b64, list):
                    img_b64 = "".join(img_b64)
                imagens.append(
                    types.Part.from_bytes(
                        data=base64.b64decode(img_b64),
                        mime_type="image/png",
                    )
                )
                bloco += "\n[GRÁFICO PNG ANEXADO]"
        textos.append(bloco)

    return "\n\n".join(textos[-max_celulas:]), imagens[-max_imagens:]


def iniciar_chat(
    api_key=None,
    notebook=None,
    model="gemini-3.5-flash-lite",
    max_celulas=15,
    max_imagens=3,
):
    """Ativa o chat flutuante do Gemini no Jupyter com leitura automática do notebook."""
    global _gem_server, _gem_client, _gem_chat

    chave = api_key or os.getenv("GEMINI_API_KEY")
    if not chave:
        raise ValueError(
            "Informe sua api_key no parâmetro iniciar_chat(api_key='...') "
            "ou defina a variável de ambiente GEMINI_API_KEY."
        )

    nb_path = _encontrar_notebook(notebook)
    _gem_client = genai.Client(api_key=chave)
    _gem_chat = _gem_client.chats.create(
        model=model,
        config=types.GenerateContentConfig(
            system_instruction=(
                "Responda em português de forma clara, objetiva e bem formatada. "
                "NUNCA use notação LaTeX com cifrões ($...$ ou $$...$$) para números ou fórmulas. "
                "Escreva números em formato brasileiro legível (ex: 73.917.606,33 ou 7 × 10⁸)."
            )
        ),
    )

    class GemHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_OPTIONS(self):
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            pergunta = data.get("pergunta", "")

            alvo = _encontrar_notebook(nb_path)
            contexto_texto, imgs = _ler_contexto(
                alvo, max_celulas=max_celulas, max_imagens=max_imagens
            )
            partes = [
                f"Pergunta do usuário: {pergunta}\n\n"
                f"Contexto automático do notebook ({alvo}):\n{contexto_texto}"
            ]
            partes.extend(imgs)

            try:
                resp = _gem_chat.send_message(partes).text
            except Exception as e:
                resp = f"Erro na API: {e}"

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"resposta": resp}).encode("utf-8"))

    if _gem_server is not None:
        _gem_server.shutdown()

    _gem_server = HTTPServer(("127.0.0.1", 0), GemHandler)
    porta = _gem_server.server_port
    threading.Thread(target=_gem_server.serve_forever, daemon=True).start()

    display(
        HTML(
            f"""
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script>
(function() {{
  ['gem-btn', 'gem-box', 'gem-style'].forEach(id => {{
    const el = document.getElementById(id);
    if (el) el.remove();
  }});

  const style = document.createElement('style');
  style.id = 'gem-style';
  style.innerHTML = `
    #gem-btn {{
      position: fixed; bottom: 24px; right: 24px; z-index: 999999;
      background: linear-gradient(135deg, #1a73e8, #4285f4); color: #fff;
      border: none; border-radius: 50%; width: 58px; height: 58px;
      font-size: 25px; cursor: pointer;
      box-shadow: 0 6px 18px rgba(26,115,232,0.45);
      transition: transform 0.15s ease;
    }}
    #gem-btn:hover {{ transform: scale(1.06); }}
    #gem-box {{
      display: none; position: fixed; top: 48px; bottom: 92px; right: 24px; z-index: 999999;
      width: 420px; background: #f8fafc; border-radius: 14px;
      box-shadow: 0 12px 32px rgba(15,23,42,0.28); flex-direction: column;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #1e293b; border: 1px solid #cbd5e1; overflow: hidden;
    }}
    #gem-head {{
      background: linear-gradient(135deg, #1a73e8, #1557b0); color: #fff;
      padding: 13px 16px; display: flex; justify-content: space-between;
      align-items: center; font-weight: 600; font-size: 14px;
    }}
    #gem-msgs {{
      flex: 1; padding: 14px; overflow-y: auto; display: flex;
      flex-direction: column; gap: 10px;
    }}
    .gem-msg {{
      padding: 10px 13px; border-radius: 12px; font-size: 13px;
      line-height: 1.5; max-width: 92%; word-wrap: break-word;
    }}
    .gem-user {{
      align-self: flex-end; background: #1a73e8; color: #fff;
      border-bottom-right-radius: 3px;
    }}
    .gem-ai {{
      align-self: flex-start; background: #ffffff; color: #1e293b;
      border: 1px solid #e2e8f0; border-bottom-left-radius: 3px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }}
    .gem-ai h1, .gem-ai h2, .gem-ai h3 {{
      color: #1a73e8; margin: 10px 0 4px 0; font-size: 13.5px;
    }}
    .gem-ai p {{ margin: 4px 0; }}
    .gem-ai ul, .gem-ai ol {{ margin: 4px 0 6px 18px; padding: 0; }}
    .gem-ai li {{ margin-bottom: 3px; }}
    .gem-ai strong {{ color: #0f172a; font-weight: 700; }}
    .gem-ai code {{
      background: #eff6ff; color: #1d4ed8; padding: 1px 5px;
      border-radius: 4px; font-family: Consolas, monospace; font-size: 12px;
    }}
    .gem-ai pre {{
      background: #0f172a; color: #e2e8f0; padding: 9px 11px;
      border-radius: 8px; overflow-x: auto; font-size: 12px; margin: 6px 0;
    }}
    .gem-ai pre code {{
      background: transparent; color: inherit; padding: 0;
    }}
    .gem-ai hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 8px 0; }}
    #gem-foot {{
      padding: 10px; background: #fff; border-top: 1px solid #e2e8f0;
      display: flex; gap: 6px;
    }}
    #gem-in {{
      flex: 1; padding: 8px 11px; font-size: 13px;
      border: 1px solid #cbd5e1; border-radius: 8px; outline: none;
    }}
    #gem-in:focus {{ border-color: #1a73e8; }}
    #gem-send {{
      background: #1a73e8; color: #fff; border: none; padding: 8px 14px;
      border-radius: 8px; cursor: pointer; font-weight: 600;
    }}
    #gem-send:hover {{ background: #1557b0; }}
  `;
  document.head.appendChild(style);

  const btn = document.createElement('button');
  btn.id = 'gem-btn';
  btn.title = 'Abrir Gemini';
  btn.textContent = '💬';
  document.body.appendChild(btn);

  const box = document.createElement('div');
  box.id = 'gem-box';
  box.innerHTML = `
    <div id="gem-head">
      <span>Gemini • Código + Gráficos</span>
      <span id="gem-close" style="cursor:pointer; font-size:16px;">✕</span>
    </div>
    <div id="gem-msgs"></div>
    <div id="gem-foot">
      <input id="gem-in" type="text" placeholder="Pergunte sobre o notebook...">
      <button id="gem-send">Enviar</button>
    </div>
  `;
  document.body.appendChild(box);

  const msgs = box.querySelector('#gem-msgs');
  const textIn = box.querySelector('#gem-in');
  const sendBtn = box.querySelector('#gem-send');

  btn.onclick = () => {{ box.style.display = box.style.display === 'flex' ? 'none' : 'flex'; }};
  box.querySelector('#gem-close').onclick = () => {{ box.style.display = 'none'; }};

  function addMsg(role, text) {{
    const div = document.createElement('div');
    if (role === 'user') {{
      div.className = 'gem-msg gem-user';
      div.textContent = text;
    }} else {{
      div.className = 'gem-msg gem-ai';
      div.innerHTML = (window.marked)
        ? marked.parse(text)
        : text.replace(/</g, "&lt;").replace(/\\n/g, "<br>");
    }}
    msgs.appendChild(div);
    msgs.scrollTop = msgs.scrollHeight;
    return div;
  }}

  async function send() {{
    const p = textIn.value.trim();
    if (!p) return;
    textIn.value = '';
    addMsg('user', p);
    const loading = addMsg('ai', '_Analisando o notebook..._');

    try {{
      const r = await fetch('http://127.0.0.1:{porta}/chat', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ pergunta: p }})
      }});
      const data = await r.json();
      loading.innerHTML = (window.marked)
        ? marked.parse(data.resposta)
        : data.resposta.replace(/</g, "&lt;").replace(/\\n/g, "<br>");
      msgs.scrollTop = msgs.scrollHeight;
    }} catch (err) {{
      loading.textContent = 'Erro ao conectar ao kernel: ' + err;
    }}
  }}

  sendBtn.onclick = send;
  textIn.onkeydown = (e) => {{ if (e.key === 'Enter') send(); }};
}})();
</script>
"""
        )
    )
    print(f"Chat flutuante ativo! Notebook: {nb_path} | Porta local: {porta}")
