#!/usr/bin/env python3
"""Uso: python organizar.py URL_O_ARCHIVO [salida.m3u]"""
import re, sys, urllib.request

def leer(origen):
    if origen.startswith(("http://", "https://")):
        req = urllib.request.Request(origen, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8-sig", errors="replace")
    with open(origen, encoding="utf-8-sig", errors="replace") as f:
        return f.read()

def canales(texto):
    info, extras = None, []
    for linea in map(str.strip, texto.splitlines()):
        if linea.startswith("#EXTINF"):
            info, extras = linea, []
        elif info and linea.startswith("#"):
            extras.append(linea)
        elif info and linea:
            yield info, extras, linea
            info, extras = None, []

def clave(c):
    grupo = re.search(r'group-title="([^"]*)"', c[0])
    nombre = re.sub(r'"[^"]*"', '""', c[0]).partition(",")[2]
    return ((grupo.group(1) if grupo else "") or "Sin grupo").lower(), nombre.strip().lower()

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    unicos = {}
    for c in canales(leer(sys.argv[1])):
        unicos.setdefault(c[2], c)
    if not unicos:
        sys.exit("No se encontraron canales: revisa que el enlace sea una lista M3U.")
    salida = sys.argv[2] if len(sys.argv) > 2 else "lista.m3u"
    with open(salida, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for info, extras, url in sorted(unicos.values(), key=clave):
            f.write("\n".join([info, *extras, url]) + "\n")
    print(f"{len(unicos)} canales guardados en {salida}")

main()
