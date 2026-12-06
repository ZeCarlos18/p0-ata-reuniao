"""Testes simulados do cliente: falhas da API reproduzidas sem chamada real à Groq."""

import unittest
from unittest.mock import Mock, patch

import requests

from ata import cliente
from ata.erros import ErroComunicacao, ErroConfiguracao, ErroCredencial, RespostaInvalida, ServicoIndisponivel
from tests.auxiliares import CHAVE_FALSA, config_de_teste

CONFIG = config_de_teste()
CORPO = {"model": "modelo-de-teste", "messages": []}


def resposta_http(status, corpo=None, cabecalhos=None):
    resposta = Mock(status_code=status, ok=status < 400, headers=cabecalhos or {})
    resposta.json.return_value = corpo if corpo is not None else {}
    return resposta


@patch("ata.cliente.requests.post")
class TestChamarModelo(unittest.TestCase):
    def test_sucesso_devolve_o_json(self, post):
        post.return_value = resposta_http(200, {"choices": []})
        self.assertEqual(cliente.chamar_modelo(CORPO, CONFIG), {"choices": []})

    def test_envia_a_chave_no_cabecalho_authorization(self, post):
        post.return_value = resposta_http(200)
        cliente.chamar_modelo(CORPO, CONFIG)
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], f"Bearer {CHAVE_FALSA}")

    def test_usa_o_timeout_configurado(self, post):
        post.return_value = resposta_http(200)
        cliente.chamar_modelo(CORPO, config_de_teste(timeout_segundos=5))
        self.assertEqual(post.call_args.kwargs["timeout"], 5)

    def test_timeout(self, post):
        post.side_effect = requests.Timeout()
        with self.assertRaisesRegex(ErroComunicacao, "não respondeu em 60 segundos"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_timeout_de_conexao_e_tratado_como_timeout(self, post):
        post.side_effect = requests.ConnectTimeout()
        with self.assertRaisesRegex(ErroComunicacao, "não respondeu"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_falha_de_conexao(self, post):
        post.side_effect = requests.ConnectionError()
        with self.assertRaisesRegex(ErroComunicacao, "conexão com a internet"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_credencial_invalida(self, post):
        post.return_value = resposta_http(401, {"error": {"message": "Invalid API Key"}})
        with self.assertRaises(ErroCredencial):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_mensagem_de_erro_nao_expoe_a_chave(self, post):
        post.return_value = resposta_http(401)
        with self.assertRaises(ErroCredencial) as contexto:
            cliente.chamar_modelo(CORPO, CONFIG)
        self.assertNotIn(CHAVE_FALSA, str(contexto.exception))

    def test_modelo_inexistente(self, post):
        post.return_value = resposta_http(404)
        with self.assertRaisesRegex(ErroConfiguracao, "modelo-de-teste"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_limite_de_uso_informa_quanto_esperar(self, post):
        post.return_value = resposta_http(429, cabecalhos={"retry-after": "12"})
        with self.assertRaisesRegex(ServicoIndisponivel, "12 segundos"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_servico_indisponivel(self, post):
        post.return_value = resposta_http(503)
        with self.assertRaisesRegex(ServicoIndisponivel, "indisponível"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_outro_erro_mostra_o_detalhe_da_api(self, post):
        post.return_value = resposta_http(400, {"error": {"message": "parâmetro inválido"}})
        with self.assertRaisesRegex(ErroComunicacao, "parâmetro inválido"):
            cliente.chamar_modelo(CORPO, CONFIG)

    def test_resposta_que_nao_e_json(self, post):
        resposta = resposta_http(200)
        resposta.json.side_effect = ValueError()
        post.return_value = resposta
        with self.assertRaises(RespostaInvalida):
            cliente.chamar_modelo(CORPO, CONFIG)


if __name__ == "__main__":
    unittest.main()
