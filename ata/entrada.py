"""Captura das anotações de reunião (terminal ou arquivo)."""

PALAVRA_FIM = "FIM"


def ler_do_terminal():
    print(f"Cole as anotações da reunião. Ao terminar, digite {PALAVRA_FIM} em uma linha sozinha.")
    linhas = []
    while True:
        try:
            linha = input()
        except EOFError:
            break
        if linha.strip().upper() == PALAVRA_FIM:
            break
        linhas.append(linha)
    return "\n".join(linhas)


def ler_do_arquivo(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def obter_anotacoes(argumentos):
    if argumentos:
        return ler_do_arquivo(argumentos[0])
    return ler_do_terminal()
