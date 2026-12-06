"""Gerador de atas: transforma anotações soltas de reunião em uma ata organizada."""

import sys

# Verificado antes dos demais imports: o tomllib só existe a partir do Python 3.11
if sys.version_info < (3, 11):
    sys.exit("Erro: este programa requer Python 3.11 ou superior (recomendado: 3.12).")

import logging

from ata import cliente, configuracao, entrada, registro, resposta, saida, solicitacao
from ata.erros import ErroAplicacao

log = logging.getLogger("ata.main")


def main(argumentos):
    saida.preparar_terminal()
    try:
        config = configuracao.carregar_configuracao()
        if not registro.configurar(config.arquivo_log, config.nivel_log):
            saida.informar(f"Aviso: não foi possível gravar o log em {config.arquivo_log}; a execução continua sem log.")
        log.info("execução iniciada | origem=%s", "arquivo" if argumentos else "terminal")
        anotacoes = entrada.obter_anotacoes(argumentos, config.limite_caracteres)
        corpo = solicitacao.montar_solicitacao(anotacoes, config)
        saida.informar("Gerando a ata, aguarde...")
        dados = cliente.chamar_modelo(corpo, config)
        ata = resposta.extrair_ata(dados)
    except ErroAplicacao as erro:
        log.warning("execução encerrada com erro | tipo=%s", type(erro).__name__)
        saida.exibir_erro(str(erro))
        return 1
    except KeyboardInterrupt:
        log.warning("execução cancelada pelo usuário")
        saida.exibir_erro("Execução cancelada pelo usuário.")
        return 130
    else:
        log.info("execução concluída | resultado=sucesso")
        saida.exibir_ata(ata)
        return 0
    finally:
        registro.encerrar()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
