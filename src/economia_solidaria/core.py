"""Núcleo do ARA 233 Economia Solidária.

Organiza, só com dados que o usuário entrega num JSON local:
- banco de tempo: saldo de horas de cada membro (deu − recebeu);
- trocas pareadas: quem oferece exatamente o que outro precisa;
- consumo coletivo: rateio justo de compras em grupo, centavo a centavo.
Nada sai da máquina. Tokens/contatos sensíveis na entrada são mascarados
na saída e nunca ecoados por inteiro.
"""
import copy
import unicodedata

DATA_REFERENCIA = "2026-12-16"
CAMPOS_SEGREDO = ("token", "senha", "chave", "segredo", "contato_token", "api_key")


class ErroEconomia(ValueError):
    pass


def mascarar(valor):
    """Mascara um segredo: mostra só 2 caracteres de cada ponta."""
    s = str(valor)
    if len(s) <= 4:
        return "••••"
    return s[:2] + "•••" + s[-2:]


def _norm(texto):
    t = unicodedata.normalize("NFKD", str(texto).strip().lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def _numero(v, campo):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ErroEconomia(f"campo '{campo}' precisa ser número")
    if v < 0:
        raise ErroEconomia(f"campo '{campo}' não pode ser negativo")
    return float(v)


def validar(dados):
    if not isinstance(dados, dict):
        raise ErroEconomia("a entrada precisa ser um objeto JSON")
    membros = dados.get("membros")
    if not isinstance(membros, list) or not membros:
        raise ErroEconomia("informe ao menos um membro em 'membros'")
    nomes = set()
    for m in membros:
        if not isinstance(m, dict) or not str(m.get("nome", "")).strip():
            raise ErroEconomia("cada membro precisa de 'nome'")
        nome = str(m["nome"]).strip()
        if _norm(nome) in nomes:
            raise ErroEconomia(f"membro repetido: {nome}")
        nomes.add(_norm(nome))
        for lista in ("oferece", "precisa"):
            itens = m.get(lista, [])
            if not isinstance(itens, list):
                raise ErroEconomia(f"'{lista}' de {nome} precisa ser uma lista")
            for it in itens:
                if not isinstance(it, dict) or not str(it.get("item", "")).strip():
                    raise ErroEconomia(f"item de '{lista}' de {nome} sem nome")
                _numero(it.get("horas", 1), f"horas de {nome}")
    for reg in dados.get("banco_tempo", []):
        if not isinstance(reg, dict) or _norm(reg.get("membro", "")) not in nomes:
            raise ErroEconomia("registro do banco de tempo para membro desconhecido")
        _numero(reg.get("deu", 0), "deu")
        _numero(reg.get("recebeu", 0), "recebeu")
    for compra in dados.get("compras_coletivas", []):
        if not isinstance(compra, dict) or not str(compra.get("item", "")).strip():
            raise ErroEconomia("compra coletiva sem 'item'")
        _numero(compra.get("custo_total", 0), "custo_total")
        parts = compra.get("participantes", [])
        if not isinstance(parts, list) or not parts:
            raise ErroEconomia(f"compra '{compra['item']}' sem participantes")
        for p in parts:
            if _norm(p) not in nomes:
                raise ErroEconomia(f"participante desconhecido na compra: {p}")
    return dados


def saldos_banco_tempo(dados):
    saldos = {str(m["nome"]).strip(): {"deu": 0.0, "recebeu": 0.0}
              for m in dados["membros"]}
    canonico = {_norm(n): n for n in saldos}
    for reg in dados.get("banco_tempo", []):
        s = saldos[canonico[_norm(reg["membro"])]]
        s["deu"] += float(reg.get("deu", 0))
        s["recebeu"] += float(reg.get("recebeu", 0))
    linhas = [{"membro": n, "deu": round(s["deu"], 2),
               "recebeu": round(s["recebeu"], 2),
               "saldo": round(s["deu"] - s["recebeu"], 2)}
              for n, s in saldos.items()]
    linhas.sort(key=lambda l: (-l["saldo"], _norm(l["membro"])))
    return linhas


def parear_trocas(dados):
    """Casa cada necessidade com quem oferece o mesmo item (sem acento/caixa)."""
    ofertas = []
    for m in dados["membros"]:
        for it in m.get("oferece", []):
            ofertas.append({"quem": str(m["nome"]).strip(),
                            "item": str(it["item"]).strip(),
                            "horas": float(it.get("horas", 1)),
                            "chave": _norm(it["item"])})
    pares, sem_par = [], []
    for m in dados["membros"]:
        nome = str(m["nome"]).strip()
        for nec in m.get("precisa", []):
            chave = _norm(nec["item"])
            candidatos = [o for o in ofertas
                          if o["chave"] == chave and _norm(o["quem"]) != _norm(nome)]
            if not candidatos:
                sem_par.append({"quem": nome, "item": str(nec["item"]).strip(),
                                "horas": float(nec.get("horas", 1))})
                continue
            candidatos.sort(key=lambda o: _norm(o["quem"]))
            o = candidatos[0]
            pares.append({"de": o["quem"], "para": nome, "item": o["item"],
                          "horas": round(min(o["horas"], float(nec.get("horas", 1))), 2)})
    pares.sort(key=lambda p: (_norm(p["para"]), _norm(p["item"])))
    sem_par.sort(key=lambda p: (_norm(p["quem"]), _norm(p["item"])))
    return pares, sem_par


def ratear_compras(dados):
    """Rateio igualitário com ajuste de centavos no primeiro participante."""
    resultado = []
    for compra in dados.get("compras_coletivas", []):
        total_cent = round(float(compra.get("custo_total", 0)) * 100)
        parts = [str(p).strip() for p in compra["participantes"]]
        base, resto = divmod(total_cent, len(parts))
        cotas = []
        for i, p in enumerate(parts):
            cent = base + (1 if i < resto else 0)
            cotas.append({"participante": p, "cota": round(cent / 100, 2)})
        resultado.append({"item": str(compra["item"]).strip(),
                          "custo_total": round(total_cent / 100, 2),
                          "cotas": cotas})
    resultado.sort(key=lambda c: _norm(c["item"]))
    return resultado


def analisar(dados):
    validar(dados)
    saldos = saldos_banco_tempo(dados)
    pares, sem_par = parear_trocas(dados)
    compras = ratear_compras(dados)
    alertas = []
    for s in saldos:
        if s["saldo"] <= -10:
            alertas.append(f"{s['membro']} está com saldo de {s['saldo']:.0f}h no "
                           "banco de tempo — vale combinar uma devolução em serviço.")
    segredos = []
    for m in dados["membros"]:
        for campo in CAMPOS_SEGREDO:
            if m.get(campo):
                segredos.append({"membro": str(m["nome"]).strip(), "campo": campo,
                                 "valor_mascarado": mascarar(m[campo])})
    if segredos:
        alertas.append("Segredos detectados na entrada foram mascarados na saída; "
                       "não compartilhe o arquivo original.")
    return {
        "comunidade": str(dados.get("comunidade", "Comunidade")).strip() or "Comunidade",
        "data_referencia": DATA_REFERENCIA,
        "membros": len(dados["membros"]),
        "banco_tempo": saldos,
        "horas_movimentadas": round(sum(s["deu"] for s in saldos), 2),
        "trocas_pareadas": pares,
        "necessidades_sem_par": sem_par,
        "compras_coletivas": compras,
        "total_consumo_coletivo": round(sum(c["custo_total"] for c in compras), 2),
        "segredos_mascarados": segredos,
        "alertas": alertas,
    }


def dados_demo():
    return {
        "comunidade": "Rede Horizonte (demo fictícia)",
        "membros": [
            {"nome": "Ana", "oferece": [{"item": "Aulas de violão", "horas": 2}],
             "precisa": [{"item": "Conserto de bicicleta", "horas": 1}]},
            {"nome": "Beto", "oferece": [{"item": "conserto de bicicleta", "horas": 3}],
             "precisa": [{"item": "Aulas de violao", "horas": 2}]},
            {"nome": "Cida", "oferece": [{"item": "Costura e reparos", "horas": 4}],
             "precisa": [{"item": "Poda do quintal", "horas": 2}]},
            {"nome": "Davi", "oferece": [{"item": "Poda do quintal", "horas": 2}],
             "precisa": [{"item": "Costura e reparos", "horas": 1}],
             "contato_token": "tok-demo-233-nao-compartilhar"},
        ],
        "banco_tempo": [
            {"membro": "Ana", "deu": 6, "recebeu": 2},
            {"membro": "Beto", "deu": 3, "recebeu": 5},
            {"membro": "Cida", "deu": 8, "recebeu": 8},
            {"membro": "Davi", "deu": 1, "recebeu": 3},
        ],
        "compras_coletivas": [
            {"item": "Café em grãos 10 kg", "custo_total": 300.0,
             "participantes": ["Ana", "Beto", "Cida"]},
            {"item": "Ferramentas compartilhadas", "custo_total": 100.0,
             "participantes": ["Ana", "Beto", "Davi"]},
        ],
    }


def demo():
    r = analisar(copy.deepcopy(dados_demo()))
    r["rotulo"] = "simulação local determinística (dados fictícios, offline)"
    return r


def formatar_texto(r):
    linhas = [f"ARA 233 Economia Solidária — {r['comunidade']}",
              f"Referência: {r['data_referencia']} · membros: {r['membros']} · "
              f"horas movimentadas no banco de tempo: {r['horas_movimentadas']:.0f}h",
              "", "Banco de horas (saldo = deu − recebeu):"]
    for s in r["banco_tempo"]:
        sinal = "+" if s["saldo"] > 0 else ""
        linhas.append(f"  {s['membro']:<8} deu {s['deu']:.0f}h · recebeu "
                      f"{s['recebeu']:.0f}h · saldo {sinal}{s['saldo']:.0f}h")
    linhas += ["", f"Trocas pareadas ({len(r['trocas_pareadas'])}):"]
    for p in r["trocas_pareadas"]:
        linhas.append(f"  {p['de']} → {p['para']}: {p['item']} ({p['horas']:.0f}h)")
    if r["necessidades_sem_par"]:
        linhas.append(f"Necessidades ainda sem par ({len(r['necessidades_sem_par'])}):")
        for n in r["necessidades_sem_par"]:
            linhas.append(f"  {n['quem']} precisa de {n['item']} ({n['horas']:.0f}h)")
    linhas += ["", f"Consumo coletivo (total R$ {r['total_consumo_coletivo']:.2f}):"]
    for c in r["compras_coletivas"]:
        cotas = ", ".join(f"{q['participante']} R$ {q['cota']:.2f}" for q in c["cotas"])
        linhas.append(f"  {c['item']} — R$ {c['custo_total']:.2f} → {cotas}")
    for a in r["alertas"]:
        linhas.append(f"⚠ {a}")
    return "\n".join(linhas)


def grafico_svg(resultado=None):
    r = resultado or demo()
    saldos = r["banco_tempo"]
    maior = max([abs(s["saldo"]) for s in saldos] + [1])
    largura, altura, meio = 880, 90 + 56 * len(saldos), 440
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
              f'height="{altura}" viewBox="0 0 {largura} {altura}">',
              '<rect width="100%" height="100%" fill="#17100b"/>',
              '<text x="36" y="44" font-family="sans-serif" font-size="24" '
              'font-weight="bold" fill="#f3e9d7">Banco de horas — saldo por membro</text>',
              f'<line x1="{meio}" y1="64" x2="{meio}" y2="{altura - 24}" '
              'stroke="#5a4632" stroke-width="2"/>']
    for i, s in enumerate(saldos):
        y = 84 + i * 56
        w = abs(s["saldo"]) / maior * 300
        x = meio if s["saldo"] >= 0 else meio - w
        cor = "#b6f09c" if s["saldo"] >= 0 else "#e08a5a"
        partes.append(f'<text x="36" y="{y + 22}" font-family="sans-serif" '
                      f'font-size="18" fill="#f3e9d7">{s["membro"]}</text>')
        partes.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" '
                      f'rx="8" fill="{cor}"/>')
        sinal = "+" if s["saldo"] > 0 else ""
        partes.append(f'<text x="{meio + (w + 12 if s["saldo"] >= 0 else -w - 64):.1f}" '
                      f'y="{y + 22}" font-family="sans-serif" font-size="18" '
                      f'fill="{cor}">{sinal}{s["saldo"]:.0f}h</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
