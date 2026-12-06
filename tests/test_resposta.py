"""Testes simulados do tratamento da resposta: respostas do modelo montadas à mão."""

import unittest

from ata.erros import EntradaInvalida, RespostaInvalida
from ata.resposta import extrair_ata

ATA_VALIDA = "DECISÕES\n- Usar Flask\n\nTAREFAS\n- Nenhuma\n\nPENDÊNCIAS\n- Nenhuma"


def dados_com(texto, motivo_fim="stop"):
    return {"choices": [{"message": {"role": "assistant", "content": texto}, "finish_reason": motivo_fim}]}


class TestExtrairAta(unittest.TestCase):
    def test_ata_valida(self):
        self.assertEqual(extrair_ata(dados_com(ATA_VALIDA)), ATA_VALIDA)

    def test_aceita_titulos_com_markdown(self):
        texto = "## DECISÕES\n- Nenhuma\n\n**TAREFAS**\n- Nenhuma\n\nPENDÊNCIAS:\n- Nenhuma"
        self.assertEqual(extrair_ata(dados_com(texto)), texto)

    def test_normaliza_espacos_e_hifens_tipograficos(self):
        texto = ATA_VALIDA.replace("Usar Flask", "Entrega da parte 2 na quarta‑feira")
        self.assertIn("parte 2 na quarta-feira", extrair_ata(dados_com(texto)))

    def test_resposta_vazia(self):
        with self.assertRaisesRegex(RespostaInvalida, "vazia"):
            extrair_ata(dados_com("   "))

    def test_conteudo_nulo(self):
        with self.assertRaisesRegex(RespostaInvalida, "vazia"):
            extrair_ata(dados_com(None))

    def test_formato_inesperado(self):
        for dados in ({}, {"choices": []}, {"choices": [{}]}, None, "texto solto"):
            with self.subTest(dados=dados), self.assertRaisesRegex(RespostaInvalida, "formato inesperado"):
                extrair_ata(dados)

    def test_resposta_cortada_pelo_limite_de_tokens(self):
        with self.assertRaisesRegex(RespostaInvalida, "limite de tokens"):
            extrair_ata(dados_com("DECISÕES\n- Usar", motivo_fim="length"))

    def test_resposta_sem_alguma_secao(self):
        with self.assertRaisesRegex(RespostaInvalida, "faltou: PENDÊNCIAS"):
            extrair_ata(dados_com("DECISÕES\n- Nenhuma\n\nTAREFAS\n- Nenhuma"))

    def test_texto_fora_do_escopo(self):
        with self.assertRaises(EntradaInvalida):
            extrair_ata(dados_com("FORA_DO_ESCOPO"))


if __name__ == "__main__":
    unittest.main()
