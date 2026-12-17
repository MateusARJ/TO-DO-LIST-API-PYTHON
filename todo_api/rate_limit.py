"""Limite de tentativas de login por e-mail, mantido em memória.

Vale para uma única réplica; com várias, o contador precisa ser compartilhado.
"""

from collections import deque
from time import monotonic

from todo_api.exceptions import MuitasTentativasError

MAXIMO = 5
JANELA = 300  # segundos
# Impede que e-mails inventados façam a memória crescer sem fim.
MAXIMO_DE_CHAVES = 10_000


class LimiteDeTentativas:
    def __init__(self) -> None:
        self._tentativas: dict[str, deque[float]] = {}

    def registrar(self, chave: str) -> None:
        """Conta uma tentativa; recusa quando a janela já está cheia."""
        agora = monotonic()
        fila = self._tentativas.pop(chave, deque())
        while fila and agora - fila[0] >= JANELA:
            fila.popleft()
        # Reinserida no fim: a primeira chave é a usada há mais tempo.
        self._tentativas[chave] = fila
        if len(self._tentativas) > MAXIMO_DE_CHAVES:
            del self._tentativas[next(iter(self._tentativas))]

        if len(fila) >= MAXIMO:
            raise MuitasTentativasError(int(JANELA - (agora - fila[0])) + 1)
        fila.append(agora)

    def limpar(self, chave: str | None = None) -> None:
        if chave is None:
            self._tentativas.clear()
        else:
            self._tentativas.pop(chave, None)


login = LimiteDeTentativas()
