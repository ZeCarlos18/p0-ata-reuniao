"""Gerador de atas: transforma anotações soltas de reunião em uma ata organizada."""

import sys

from ata import cliente, configuracao, entrada, resposta, saida, solicitacao


def main(argumentos):
    config = configuracao.carregar_configuracao()
    anotacoes = entrada.obter_anotacoes(argumentos)
    corpo = solicitacao.montar_solicitacao(anotacoes, config.modelo)
    dados = cliente.chamar_modelo(corpo, config)
    ata = resposta.extrair_ata(dados)
    saida.exibir_ata(ata)


if __name__ == "__main__":
    main(sys.argv[1:])
