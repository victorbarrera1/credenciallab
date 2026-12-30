# Fuentes, atribución y licencias de datos

| Recurso | Versión fijada / licencia reportada | Uso en CredencialLab |
|---|---|---|
| [C2PA public test files](https://github.com/c2pa-org/public-testfiles) | commit `22beccc075707475b038d8789d0136c009e43143`; CC BY-SA 4.0 en README/licencia del repositorio | Referencias de 20 fixtures; no se incluye ningún binario. Cada referencia conserva ruta, URL por commit, Git blob SHA-1, tamaño observado y SHA-256. |
| [c2pa-python](https://github.com/contentauth/c2pa-python) | release instalado y probado `0.38.1` (el `pyproject.toml` del repo declara MIT OR Apache-2.0; contiene archivos de licencia Apache/MIT) | Dependencia opcional instalada desde PyPI; no se copia código fuente. |

Los hashes SHA-256 se calcularon descargando temporalmente las 20 imágenes referenciadas de la ruta raw correspondiente al commit; los bytes no se conservaron en el paquete. El registro se etiqueta como benchmark de CredencialLab y no como resultado de una suite de conformidad oficial. El repo público indica CC BY-SA 4.0 para su colección, pero pueden existir avisos específicos en directorios. Lee los avisos concretos antes de reutilizar una muestra. La licencia MIT en `LICENSE` cubre únicamente el código original de CredencialLab; no extiende licencia a datos ni dependencias.

## Atribución sugerida para uso separado del corpus

“C2PA public test files, c2pa-org, https://github.com/c2pa-org/public-testfiles, commit 22beccc075707475b038d8789d0136c009e43143, CC BY-SA 4.0. Las referencias y hashes se seleccionaron y etiquetaron para CredencialLab; los archivos no se incluyen aquí.”
