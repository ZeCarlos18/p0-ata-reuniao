"""Testes da preparação da solicitação, sem chamada ao modelo."""

import unittest

from ata.solicitacao import INSTRUCOES, MARCADOR_FORA_DO_ESCOPO, montar_solicitacao
from tests.auxiliares import config_de_teste


class TestMontarSolicitacao(unittest.TestCase):
    def test_usa_os_parametros_da_configuracao(self):
        corpo = montar_solicitacao("anotações", config_de_teste(temperatura=0.5, max_tokens=300))
        self.assertEqual(corpo["model"], "modelo-de-teste")
        self.assertEqual(corpo["temperature"], 0.5)
        self.assertEqual(corpo["max_completion_tokens"], 300)
        self.assertEqual(corpo["reasoning_effort"], "low")

    def test_envia_instrucoes_e_anotacoes_em_mensagens_separadas(self):
        mensagens = montar_solicitacao("Ana fica com o slide", config_de_teste())["messages"]
        self.assertEqual(mensagens[0], {"role": "system", "content": INSTRUCOES})
        self.assertEqual(mensagens[1], {"role": "user", "content": "Ana fica com o slide"})

    def test_omite_esforco_de_raciocinio_quando_vazio(self):
        corpo = montar_solicitacao("anotações", config_de_teste(esforco_raciocinio=""))
        self.assertNotIn("reasoning_effort", corpo)

    def test_instrucoes_pedem_as_tres_secoes_e_o_marcador(self):
        for trecho in ("DECISÕES", "TAREFAS", "PENDÊNCIAS", "não informado", MARCADOR_FORA_DO_ESCOPO):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, INSTRUCOES)


if __name__ == "__main__":
    unittest.main()
