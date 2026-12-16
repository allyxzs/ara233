# ARA 233 · Economia Solidária

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo do ARA 233">

**Trocas, banco de tempo e consumo coletivo — a rede se organiza sem
dinheiro no meio e sem sair da sua máquina.**

O ARA 233 recebe um JSON local com os membros da sua comunidade e devolve
três coisas práticas: o **saldo do banco de horas** de cada pessoa
(deu − recebeu), as **trocas pareadas** (quem oferece exatamente o que
outro precisa, ignorando acento e caixa) e o **rateio do consumo
coletivo** fechando o centavo entre os participantes. Necessidades ainda
sem par aparecem numa lista própria, para a rede saber o que falta.

![print da interface](assets/print.png)

## Demo (saída real, determinística e offline)

```text
ARA 233 Economia Solidária — Rede Horizonte (demo fictícia)
Referência: 2026-12-16 · membros: 4 · horas movimentadas no banco de tempo: 18h

Banco de horas (saldo = deu − recebeu):
  Ana      deu 6h · recebeu 2h · saldo +4h
  Cida     deu 8h · recebeu 8h · saldo 0h
  Beto     deu 3h · recebeu 5h · saldo -2h
  Davi     deu 1h · recebeu 3h · saldo -2h

Trocas pareadas (4):
  Beto → Ana: conserto de bicicleta (1h)
  Ana → Beto: Aulas de violão (2h)
  Davi → Cida: Poda do quintal (2h)
  Cida → Davi: Costura e reparos (1h)

Consumo coletivo (total R$ 400.00):
  Café em grãos 10 kg — R$ 300.00 → Ana R$ 100.00, Beto R$ 100.00, Cida R$ 100.00
  Ferramentas compartilhadas — R$ 100.00 → Ana R$ 33.34, Beto R$ 33.33, Davi R$ 33.33
⚠ Segredos detectados na entrada foram mascarados na saída; não compartilhe o arquivo original.
```

## Como rodar

Requer só Python 3.10+ (biblioteca padrão, zero dependências):

```bash
./bin/ara233 demo                              # simulação fictícia
./bin/ara233 analisar exemplo/rede-exemplo.json
./bin/ara233 grafico assets/grafico.svg
./bin/ara233 serve                             # http://127.0.0.1:2330
make check                                     # testes + gráfico byte a byte
```

O formato de entrada está em `exemplo/rede-exemplo.json`: `membros`
(com `oferece`/`precisa` em horas), `banco_tempo` (`deu`/`recebeu`) e
`compras_coletivas` (`custo_total` + `participantes`).

![gráfico de saldos](assets/grafico.svg)

## API local

| Rota | O que faz |
| --- | --- |
| `GET /api/health` | `{"ok": true, "agente": "ara233", "porta": 2330}` |
| `GET /api/demo` | resultado da simulação fictícia em JSON |
| `POST /api/analisar` | corpo = JSON da comunidade; devolve saldos, trocas e rateio |

## Privacidade

Tudo roda em `127.0.0.1:2330`, sem rede externa, sem CDN e sem
telemetria. Se a entrada trouxer campos como `token` ou `senha`, eles
são **mascarados na saída** e nunca ecoados por inteiro — mas o arquivo
original continua sensível: não o compartilhe.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem saldos, pareamento (acento/caixa, sem troca consigo mesmo),
rateio com ajuste de centavos, mascaramento, validações, demo/gráfico
determinísticos e o servidor (health/demo/POST/página).

## Licença

MIT © 2026 allyxzs — veja `LICENSE`.
