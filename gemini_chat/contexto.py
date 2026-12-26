"""Seleção de contexto: mapa do notebook, dependências, BM25 e memória do estudo."""

from __future__ import annotations

import ast
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

MAX_MAP_CHARS = 40_000
MAX_MEMORY_CHARS = 12_000
_COMUNS = set("a o e as os um uma de da do das dos em no na que por para com como qual quais meu minha isso esse essa".split())


@dataclass
class Celula:
    numero: int
    tipo: str
    fonte: str
    saida: str = ""
    erro: bool = False
    imagens: list = field(default_factory=list)
    cria: set = field(default_factory=set)
    usa: set = field(default_factory=set)

    @property
    def texto(self) -> str:
        bloco = f"### Célula {self.numero} ({self.tipo})\n{self.fonte}"
        return bloco + (f"\nSaída:\n{self.saida}" if self.saida else "")


def analisar(celula: Celula) -> None:
    """Descobre os nomes que a célula cria (ou altera) e os que usa."""
    if celula.tipo != "code":
        return
    # Comandos mágicos do Jupyter não são Python válido.
    codigo = "\n".join(l for l in celula.fonte.splitlines() if not l.lstrip().startswith(("%", "!")))
    try:
        arvore = ast.parse(codigo)
    except (SyntaxError, ValueError):
        return
    for no in ast.walk(arvore):
        if isinstance(no, ast.Name):
            (celula.usa if isinstance(no.ctx, ast.Load) else celula.cria).add(no.id)
        elif isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            celula.cria.add(no.name)
        elif isinstance(no, (ast.Import, ast.ImportFrom)):
            celula.cria.update((a.asname or a.name).split(".")[0] for a in no.names)
        elif isinstance(no, (ast.Subscript, ast.Attribute)) and isinstance(no.ctx, ast.Store):
            base = no.value
            while isinstance(base, (ast.Subscript, ast.Attribute)):
                base = base.value
            if isinstance(base, ast.Name):
                celula.cria.add(base.id)
        elif isinstance(no, ast.AugAssign) and isinstance(no.target, ast.Name):
            celula.usa.add(no.target.id)


def _termos(texto: str) -> list[str]:
    sem_acento = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return [t for t in re.findall(r"[a-z0-9]{2,}", sem_acento) if t not in _COMUNS]


def _bm25(celulas: list[Celula], pergunta: str) -> list[float]:
    docs = [Counter(_termos(c.texto)) for c in celulas]
    media = sum(sum(d.values()) for d in docs) / max(1, len(docs)) or 1
    consulta = set(_termos(pergunta))
    frequencia = {t: sum(t in d for d in docs) for t in consulta}
    notas = []
    for d in docs:
        tamanho = sum(d.values())
        notas.append(sum(
            math.log(1 + (len(docs) - frequencia[t] + 0.5) / (frequencia[t] + 0.5))
            * d[t] * 2.5 / (d[t] + 1.5 * (0.25 + 0.75 * tamanho / media))
            for t in consulta if d[t]
        ))
    return notas


def _citadas(pergunta: str) -> set[int]:
    numeros: set[int] = set()
    for trecho in re.findall(r"c[ée]lulas?\s+((?:\d+(?:\s*(?:,|e|-|a)\s*)?)+)", pergunta.lower()):
        for ini, fim in re.findall(r"(\d+)(?:\s*(?:-|a)\s*(\d+))?", trecho):
            numeros.update(range(int(ini), min(int(fim or ini), int(ini) + 500) + 1))
    return numeros


def mapa(celulas: list[Celula]) -> str:
    """Uma linha por célula, para o modelo saber o que existe."""
    linhas = []
    for c in celulas:
        primeira = next((l.strip() for l in c.fonte.splitlines() if l.strip()), "")
        cria = f" | cria: {', '.join(sorted(c.cria)[:8])}" if c.cria else ""
        linhas.append(f"{c.numero} [{c.tipo}] {primeira[:80]}{cria}{' | ERRO' if c.erro else ''}")
    return "\n".join(linhas)[-MAX_MAP_CHARS:]


def selecionar(celulas: list[Celula], pergunta: str, orcamento: int, max_celulas: int) -> list[Celula]:
    """Devolve as células escolhidas, da mais para a menos importante."""
    if not celulas:
        return []
    citadas = _citadas(pergunta)
    nomes = set(re.findall(r"[A-Za-z_]\w*", pergunta))
    similar = _bm25(celulas, pergunta)
    maior = max(similar) or 1
    notas = []
    for i, c in enumerate(celulas):
        nota = 100 * similar[i] / maior + 50 * (i + 1) / len(celulas)
        if re.search(r"#\s*fixar\b", c.fonte, re.I):
            nota += 1000
        if c.numero in citadas:
            nota += 900
        if nomes & c.cria:
            nota += 500
        if c.erro:
            nota += 300
        notas.append(nota)

    escolhidas: dict[int, Celula] = {}
    usados = 0

    def incluir(i: int) -> bool:
        nonlocal usados
        c = celulas[i]
        if c.numero in escolhidas:
            return False
        if len(escolhidas) >= max_celulas or usados + len(c.texto) + 2 > orcamento:
            return False
        escolhidas[c.numero] = c
        usados += len(c.texto) + 2
        return True

    for i in sorted(range(len(celulas)), key=lambda i: -notas[i]):
        if not incluir(i):
            continue
        # Puxa em cadeia as células anteriores que criaram o que esta usa.
        fila = [i]
        while fila:
            atual = fila.pop(0)
            faltam = celulas[atual].usa
            for j in range(atual - 1, -1, -1):
                if faltam & celulas[j].cria and incluir(j):
                    fila.append(j)
    return list(escolhidas.values())


class Memoria:
    """Anotações do estudo, em um arquivo que o usuário pode editar."""

    def __init__(self, notebook: Path):
        self.caminho = notebook.with_name(f"{notebook.stem}_memoria.md")

    def ler(self) -> str:
        if not self.caminho.is_file():
            return ""
        return self.caminho.read_text(encoding="utf-8")[-MAX_MEMORY_CHARS:]

    def anotar(self, texto: str) -> None:
        with self.caminho.open("a", encoding="utf-8") as arquivo:
            arquivo.write(texto.strip() + "\n")


def resumo_selecao(numeros: list[int]) -> str:
    faixas: list[list[int]] = []
    for n in sorted(numeros):
        if faixas and n == faixas[-1][1] + 1:
            faixas[-1][1] = n
        else:
            faixas.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in faixas) or "nenhuma"
