#!/usr/bin/env python3
"""Pruebas puras del clasificador; no importan Avatar ni sus módulos con efectos."""

import sys

sys.dont_write_bytecode = True

import enrutador_intenciones as enrutador


CASOS = (
    ("Regla permanente: responde con frases breves", "reglas_permanentes"),
    ("Guarda esta regla: no preguntes el radicado si está en memoria", "reglas_permanentes"),
    ("Mis reglas", "reglas_permanentes"),
    ("Ver reglas", "reglas_permanentes"),
    ("Eliminar regla 3", "reglas_permanentes"),
    ("Hola, ¿cómo estás?", None),
    ("¿Qué significa acta de conciliación?", None),
    ("¿Qué es un memorial?", None),
)


def ejecutar_pruebas():
    llamadas = []

    def crear_handler(nombre):
        def handler(_texto):
            llamadas.append(nombre)
            return nombre
        return handler

    handlers = {
        nombre: crear_handler(nombre)
        for _, esperado in CASOS if esperado
        for nombre in (esperado,)
    }
    for frase, esperado in CASOS:
        obtenido = enrutador.clasificar_intencion(frase)
        assert obtenido == esperado, f"{frase!r}: esperado {esperado!r}, obtenido {obtenido!r}"
        antes = len(llamadas)
        respuesta = enrutador.interceptar_chat(frase, handlers)
        if esperado is None:
            assert respuesta is None and len(llamadas) == antes, f"Se despachó una consulta general: {frase!r}"
        else:
            assert respuesta == esperado, f"No se despachó a {esperado}: {frase!r}"
            assert llamadas[antes:] == [esperado], f"Más de un módulo atendió {frase!r}: {llamadas[antes:]}"

    print(f"OK: {len(CASOS)} frases clasificadas y despachadas sin importar Avatar, archivos ni audio.")


if __name__ == "__main__":
    ejecutar_pruebas()
