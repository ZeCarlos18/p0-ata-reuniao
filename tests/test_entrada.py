"""Testes da captura e validação das anotações, sem chamada ao modelo."""

import unittest
from unittest.mock import patch

from ata.entrada import ler_do_terminal, validar_anotacoes
from ata.erros import EntradaInvalida

LIMITE = 100


class TestLerDoTerminal(unittest.TestCase):
    @patch("builtins.print")
    @patch("builtins.input", side_effect=["linha 1", "linha 2", "fim", "ignorada"])
    def test_para_ao_digitar_fim(self, _input, _print):
        self.assertEqual(ler_do_terminal(), "linha 1\nlinha 2")

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["﻿FIM"])
    def test_ignora_bom_enviado_pelo_powershell(self, _input, _print):
        self.assertEqual(ler_do_terminal(), "")

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["linha 1", EOFError])
    def test_fim_do_arquivo_encerra_a_leitura(self, _input, _print):
        self.assertEqual(ler_do_terminal(), "linha 1")


class TestValidarAnotacoes(unittest.TestCase):
    def test_remove_espacos_nas_pontas(self):
        self.assertEqual(validar_anotacoes("  Ana fica com o slide  \n", LIMITE), "Ana fica com o slide")

    def test_entrada_vazia_e_bloqueada(self):
        for texto in ("", "   ", "\n\n\t"):
            with self.subTest(texto=texto), self.assertRaisesRegex(EntradaInvalida, "Nenhuma anotação"):
                validar_anotacoes(texto, LIMITE)

    def test_texto_no_limite_e_aceito(self):
        self.assertEqual(len(validar_anotacoes("x" * LIMITE, LIMITE)), LIMITE)

    def test_texto_acima_do_limite_e_bloqueado(self):
        with self.assertRaisesRegex(EntradaInvalida, "limite é 100"):
            validar_anotacoes("x" * (LIMITE + 1), LIMITE)


if __name__ == "__main__":
    unittest.main()
