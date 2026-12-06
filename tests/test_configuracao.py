"""Testes do carregamento da configuração (.env e config.toml), sem chamada ao modelo."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ata.configuracao import ARQUIVO_CONFIG, carregar_configuracao, ler_chave
from ata.erros import ErroConfiguracao, ErroCredencial

CHAVE = "chave-falsa-de-teste"


# load_dotenv é desativado para que o .env real do projeto não interfira nos testes
@patch("ata.configuracao.load_dotenv")
class TestCarregarConfiguracao(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.texto_original = ARQUIVO_CONFIG.read_text(encoding="utf-8")

    def carregar(self, texto=None, chave=CHAVE):
        caminho = Path(self.pasta.name) / "config.toml"
        caminho.write_text(self.texto_original if texto is None else texto, encoding="utf-8")
        with patch.dict(os.environ, {"GROQ_API_KEY": chave}):
            return carregar_configuracao(caminho)

    def alterado(self, antigo, novo):
        self.assertIn(antigo, self.texto_original)
        return self.texto_original.replace(antigo, novo)

    def test_config_toml_do_projeto_e_valido(self, _):
        config = self.carregar()
        self.assertEqual(config.modelo, "openai/gpt-oss-120b")
        self.assertEqual(config.arquivo_log, Path(self.pasta.name) / "logs/execucoes.log")

    def test_chave_nao_aparece_na_representacao(self, _):
        self.assertNotIn(CHAVE, repr(self.carregar()))

    def test_chave_ausente(self, _):
        for chave in ("", "   ", "sua_chave_aqui"):
            with self.subTest(chave=chave), self.assertRaises(ErroCredencial):
                self.carregar(chave=chave)

    def test_arquivo_de_configuracao_ausente(self, _):
        with patch.dict(os.environ, {"GROQ_API_KEY": CHAVE}), self.assertRaisesRegex(ErroConfiguracao, "não foi encontrado"):
            carregar_configuracao(Path(self.pasta.name) / "nao_existe.toml")

    def test_erro_de_sintaxe(self, _):
        with self.assertRaisesRegex(ErroConfiguracao, "erro de sintaxe"):
            self.carregar("[modelo\nnome = ")

    def test_parametro_faltando(self, _):
        with self.assertRaisesRegex(ErroConfiguracao, r"'max_tokens' na seção \[modelo\]"):
            self.carregar(self.alterado("max_tokens = 2048", ""))

    def test_tipo_invalido(self, _):
        for antigo, novo in (('max_tokens = 2048', 'max_tokens = "muitos"'), ("temperatura = 0.2", "temperatura = true")):
            with self.subTest(novo=novo), self.assertRaisesRegex(ErroConfiguracao, "valor inválido"):
                self.carregar(self.alterado(antigo, novo))

    def test_valores_fora_da_faixa(self, _):
        casos = (
            ("temperatura = 0.2", "temperatura = 3"),
            ("max_tokens = 2048", "max_tokens = 0"),
            ('esforco_raciocinio = "low"', 'esforco_raciocinio = "maximo"'),
            ("timeout_segundos = 60", "timeout_segundos = -1"),
            ('nivel = "INFO"', 'nivel = "TUDO"'),
        )
        for antigo, novo in casos:
            with self.subTest(novo=novo), self.assertRaisesRegex(ErroConfiguracao, "Valor inválido"):
                self.carregar(self.alterado(antigo, novo))


class TestArquivoEnv(unittest.TestCase):
    """Lê um .env real em pasta temporária, nas codificações que o Windows costuma gerar."""

    def ler_chave_de(self, conteudo, codificacao):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / ".env"
            arquivo.write_text(conteudo, encoding=codificacao)
            # patch.dict restaura o ambiente depois do teste; a chave real não interfere
            with patch("ata.configuracao.ARQUIVO_ENV", arquivo), patch.dict(os.environ):
                os.environ.pop("GROQ_API_KEY", None)
                return ler_chave()

    def test_env_em_utf8_com_bom_e_aceito(self):
        self.assertEqual(self.ler_chave_de(f"GROQ_API_KEY={CHAVE}\n", "utf-8-sig"), CHAVE)

    def test_env_em_utf16_gera_mensagem_clara(self):
        with self.assertRaisesRegex(ErroConfiguracao, "não está em UTF-8"):
            self.ler_chave_de(f"GROQ_API_KEY={CHAVE}\n", "utf-16")


if __name__ == "__main__":
    unittest.main()
