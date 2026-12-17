"""Erros de domínio, sem dependência de HTTP."""


class TarefaNaoEncontradaError(Exception):
    """A tarefa pedida não existe."""


class EmailJaCadastradoError(Exception):
    """Outro usuário já usa este e-mail."""


class CredenciaisInvalidasError(Exception):
    """E-mail e senha não conferem."""


class MuitasTentativasError(Exception):
    """Login bloqueado por um tempo."""

    def __init__(self, espera: int) -> None:
        super().__init__('Muitas tentativas de login. Aguarde alguns minutos.')
        self.espera = espera


class FiltroInvalidoError(Exception):
    """A combinação de filtros da listagem é inválida."""
