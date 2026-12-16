import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from economia_solidaria import core
from economia_solidaria.server import fazer_handler


class TestNucleo(unittest.TestCase):
    def test_saldo_banco_tempo(self):
        r = core.demo()
        saldos = {s["membro"]: s["saldo"] for s in r["banco_tempo"]}
        self.assertEqual(saldos, {"Ana": 4, "Beto": -2, "Cida": 0, "Davi": -2})

    def test_saldos_ordenados_do_maior_para_o_menor(self):
        r = core.demo()
        self.assertEqual(r["banco_tempo"][0]["membro"], "Ana")

    def test_trocas_pareadas_ignoram_acento_e_caixa(self):
        r = core.demo()
        pares = {(p["de"], p["para"]) for p in r["trocas_pareadas"]}
        self.assertEqual(pares, {("Beto", "Ana"), ("Ana", "Beto"),
                                 ("Davi", "Cida"), ("Cida", "Davi")})
        self.assertEqual(r["necessidades_sem_par"], [])

    def test_necessidade_sem_par_e_listada(self):
        dados = core.dados_demo()
        dados["membros"][0]["precisa"] = [{"item": "Aula de japonês", "horas": 1}]
        r = core.analisar(dados)
        self.assertEqual(len(r["necessidades_sem_par"]), 1)
        self.assertEqual(r["necessidades_sem_par"][0]["quem"], "Ana")

    def test_ninguem_troca_consigo_mesmo(self):
        dados = {"membros": [{"nome": "Ana",
                              "oferece": [{"item": "Bolo", "horas": 1}],
                              "precisa": [{"item": "Bolo", "horas": 1}]}]}
        r = core.analisar(dados)
        self.assertEqual(r["trocas_pareadas"], [])
        self.assertEqual(len(r["necessidades_sem_par"]), 1)

    def test_rateio_fecha_o_centavo(self):
        r = core.demo()
        ferramentas = [c for c in r["compras_coletivas"]
                       if c["item"].startswith("Ferramentas")][0]
        cotas = [q["cota"] for q in ferramentas["cotas"]]
        self.assertEqual(cotas, [33.34, 33.33, 33.33])
        self.assertAlmostEqual(sum(cotas), 100.0)

    def test_segredo_mascarado_nunca_inteiro(self):
        r = core.demo()
        texto = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("tok-demo-233-nao-compartilhar", texto)
        self.assertEqual(r["segredos_mascarados"][0]["valor_mascarado"], "to•••ar")

    def test_mascarar_curto(self):
        self.assertEqual(core.mascarar("abc"), "••••")

    def test_validacao_membro_repetido(self):
        with self.assertRaises(core.ErroEconomia):
            core.analisar({"membros": [{"nome": "Ana"}, {"nome": "ana"}]})

    def test_validacao_participante_desconhecido(self):
        dados = core.dados_demo()
        dados["compras_coletivas"][0]["participantes"] = ["Zé"]
        with self.assertRaises(core.ErroEconomia):
            core.analisar(dados)

    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.formatar_texto(core.demo()),
                         core.formatar_texto(core.demo()))

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Banco de horas", svg)
        self.assertIn("+4h", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        codigo, corpo = self._get("/api/health")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara233", "porta": 2330})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["membros"], 4)
        _, pagina = self._get("/")
        self.assertIn("Banco de horas", pagina)

    def test_post_analisar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps(core.dados_demo()).encode("utf-8"),
            headers={"content-type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            dados = json.loads(r.read().decode("utf-8"))
        self.assertEqual(len(dados["trocas_pareadas"]), 4)


if __name__ == "__main__":
    unittest.main()
