"""Testes do log: executa o fluxo completo com a API simulada e confere o que foi gravado."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import main
from ata.configuracao import ARQUIVO_CONFIG

CHAVE_SECRETA = "gsk_chave_secreta_de_teste"
ANOTACOES = "Reunião de teste\n- Fulana Exemplar fica com o relatório até sexta"
ATA = "DECISÕES\n- Nenhuma\n\nTAREFAS\n- Relatório | Responsável: Fulana Exemplar | Prazo: sexta\n\nPENDÊNCIAS\n- Nenhuma"


def resposta_da_api(status=200):
    resposta = Mock(status_code=status, ok=status < 400, headers={})
    resposta.json.return_value = {
        "choices": [{"message": {"content": ATA}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 310, "completion_tokens": 120, "total_tokens": 430},
    }
    return resposta


@patch("ata.configuracao.load_dotenv")
@patch.dict(os.environ, {"GROQ_API_KEY": CHAVE_SECRETA})
class TestRegistro(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)
        # Cópia do config.toml do projeto: o log vai para a pasta temporária
        config = self.pasta / "config.toml"
        config.write_text(ARQUIVO_CONFIG.read_text(encoding="utf-8"), encoding="utf-8")
        self.arquivo_log = self.pasta / "logs" / "execucoes.log"
        self.anotacoes = self.pasta / "anotacoes.txt"
        self.anotacoes.write_text(ANOTACOES, encoding="utf-8")
        patcher = patch("ata.configuracao.ARQUIVO_CONFIG", config)
        patcher.start()
        self.addCleanup(patcher.stop)

    def executar(self, resposta):
        with patch("ata.cliente.requests.post", return_value=resposta), \
                redirect_stdout(io.StringIO()) as saida, redirect_stderr(io.StringIO()):
            codigo = main.main([str(self.anotacoes)])
        return codigo, saida.getvalue(), self.arquivo_log.read_text(encoding="utf-8")

    def test_execucao_com_sucesso_registra_metadados(self, _):
        codigo, saida, log = self.executar(resposta_da_api())
        self.assertEqual(codigo, 0)
        self.assertIn("Fulana Exemplar", saida)
        for trecho in ("execução iniciada", "caracteres=", "modelo=openai/gpt-oss-120b", "status=200",
                       "tokens_total=430", "motivo_fim=stop", "resultado=sucesso"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, log)

    def test_log_nao_guarda_chave_anotacoes_nem_ata(self, _):
        for status in (200, 401):
            with self.subTest(status=status):
                _, _, log = self.executar(resposta_da_api(status))
                self.assertNotIn(CHAVE_SECRETA, log)
                self.assertNotIn("Fulana Exemplar", log)
                self.assertNotIn("relatório", log)

    def test_erro_registra_o_tipo_e_o_status(self, _):
        codigo, _, log = self.executar(resposta_da_api(401))
        self.assertEqual(codigo, 1)
        self.assertIn("status=401", log)
        self.assertIn("tipo=ErroCredencial", log)


if __name__ == "__main__":
    unittest.main()
