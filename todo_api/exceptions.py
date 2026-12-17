"""Erros de domínio, sem dependência de HTTP."""


class TarefaNaoEncontradaError(Exception):
    """A tarefa pedida não existe."""


class FiltroInvalidoError(Exception):
    """A combinação de filtros da listagem é inválida."""
