# cjg_donacion

Skill para generar contratos de donación de dinero en PDF con el formato del estudio (modelo Caucas).
Es la versión de donación de [cjg_mutuo](https://github.com/cjg044-wq/cjg_mutuo) y no tiene cláusula de devolución.

- `SKILL.md`: instrucciones de la skill (qué datos pedir, validaciones y cómo generar).
- `scripts/generar_donacion.py`: genera el PDF a partir de un JSON.
- `ejemplos/datos_ejemplo.json`: estructura de datos de ejemplo, con datos ficticios.

```bash
pip install reportlab
python3 scripts/generar_donacion.py ejemplos/datos_ejemplo.json Contrato_Donacion_Ejemplo.pdf
```
