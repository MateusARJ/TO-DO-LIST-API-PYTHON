"""Banco de dados simples em memória."""

from todo_api.squemas.taskSquema import TaskDB


db: list[TaskDB] = []
