import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from apresentacoes_que_conectam.core import (  # noqa: E402
    analisar, apresentacao_demo, apresentacao_fraca_demo, demo_texto,
    formatar, grafico_svg, mascarar_segredos,
)
from apresentacoes_que_conectam.server import criar_servidor  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_arco_completo_e_nota_alta(self):
        a = analisar(apresentacao_demo())
        self.assertGreaterEqual(a["pontuacao"], 90)
        self.assertEqual(a["arcoFaltando"], [])
        self.assertEqual(len(a["arcoPresente"]), 6)

    def test_tempo_de_fala_pelo_roteiro(self):
        a = analisar(apresentacao_demo())
        self.assertEqual(a["totalPalavras"], 1650)
        self.assertAlmostEqual(a["tempoFalaMin"], 12.7, places=1)
        self.assertLess(a["tempoFalaMin"], a["duracaoMin"])

    def test_apresentacao_fraca_penalizada(self):
        a = analisar(apresentacao_fraca_demo())
        self.assertLess(a["pontuacao"], 45)
        self.assertEqual(a["slidesDensos"], 3)
        self.assertIn("Gancho", a["arcoFaltando"])

    def test_roteiro_que_estoura_o_palco(self):
        ap = apresentacao_demo()
        ap["duracaoMin"] = 5
        a = analisar(ap)
        self.assertTrue(any("estourar" in x for x in a["alertas"]))

    def test_arco_fora_de_ordem(self):
        ap = apresentacao_demo()
        ap["slides"] = list(reversed(ap["slides"]))
        a = analisar(ap)
        self.assertTrue(any("ordem do arco" in x for x in a["alertas"]))

    def test_mascara_segredos(self):
        s = mascarar_segredos("token=abc123 falar com ana@exemplo.com")
        self.assertNotIn("abc123", s)
        self.assertNotIn("ana@exemplo.com", s)

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(demo_texto(), demo_texto())
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("arco narrativo", grafico_svg())

    def test_formatacao(self):
        ap = apresentacao_demo()
        texto = formatar(ap, analisar(ap))
        self.assertIn("Arco narrativo: Gancho", texto)
        self.assertIn("palavras no slide", texto)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(("127.0.0.1", 0))
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo), {"ok": True, "agente": "ara208", "porta": 2080})

    def test_demo(self):
        _, corpo = self._get("/api/demo")
        j = json.loads(corpo)
        self.assertGreaterEqual(j["analise"]["pontuacao"], 90)
        self.assertEqual(j["referencia"], "2026-12-16")

    def test_post_analisar(self):
        dados = json.dumps(apresentacao_demo()).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            j = json.loads(r.read().decode("utf-8"))
        self.assertEqual(j["analise"]["totalSlides"], 6)

    def test_post_invalido_400(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=b"{quebrado", method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)

    def test_pagina(self):
        _, html = self._get("/")
        for trecho in ("Apresentações que", "Arco narrativo", "slide"):
            self.assertIn(trecho, html)


if __name__ == "__main__":
    unittest.main()
