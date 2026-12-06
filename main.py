"""Gerador de atas: transforma anotações soltas de reunião em uma ata organizada."""

import sys

from ata import cliente, configuracao, entrada, resposta, saida, solicitacao
from ata.erros import ErroAplicacao


def main(argumentos):
    saida.preparar_terminal()
    try:
        config = configuracao.carregar_configuracao()
        anotacoes = entrada.obter_anotacoes(argumentos, config.limite_caracteres)
        corpo = solicitacao.montar_solicitacao(anotacoes, config)
        saida.informar("Gerando a ata, aguarde...")
        dados = cliente.chamar_modelo(corpo, config)
        ata = resposta.extrair_ata(dados)
    except ErroAplicacao as erro:
        saida.exibir_erro(str(erro))
        return 1
    except KeyboardInterrupt:
        saida.exibir_erro("Execução cancelada pelo usuário.")
        return 130
    saida.exibir_ata(ata)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
