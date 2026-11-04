# Sistema de Tickets de Soporte (v2)

**Universidad Católica Boliviana "San Pablo" (UCB)**
**Materia:** Estructura de Datos, Proyecto Final (versión v2)
**Dominio:** Sistema de tickets de soporte
**Autor:** Santiago Encinas Jadue
**Branch:** v2

## De qué trata

Es un sistema por consola para manejar solicitudes de soporte. Los tickets se registran, esperan su turno, se atienden, se resuelven y al final quedan guardados en un historial. Además, cualquier ticket se puede buscar al instante por su ID.

En la v1 la prioridad (BAJA, MEDIA, ALTA) solo se guardaba y no servía para nada, porque todo se atendía por orden de llegada. En esta v2 arreglé eso: ahora también se puede atender por prioridad usando un heap. Lo de la v1 sigue funcionando igual, no lo rehice.

## Qué cambié respecto a la v1

| | v1 | v2 |
|---|---|---|
| Cómo se atiende | Solo por orden de llegada (`atender_siguiente`) | Por orden de llegada o por prioridad (`atender_por_prioridad`) |
| La prioridad | Solo se registraba | Decide quién se atiende primero |
| Estructuras | Cola, Tabla Hash y Lista | Cola, Tabla Hash, Lista y Heap |
| Archivos nuevos | | `src/heap_prioridad.py` y `tests/test_heap.py` |

Además toqué un poco `cola_soporte.py` (le agregué el método `eliminar`) y `sistema_soporte.py` (para conectar el heap).

## Ficha de análisis del dominio

| # | Qué necesita el dominio | Estructura | Operación clave | Complejidad |
|---|---|---|---|---|
| 1 | Atender los pendientes en orden de llegada | Cola (FIFO) | `encolar` / `desencolar` | O(1) |
| 2 | Encontrar un ticket por su ID | Tabla Hash | `insertar` / `buscar` | O(1) promedio |
| 3 | Guardar el historial de tickets resueltos | Lista | `append` / recorrido | O(1) agregar, O(n) recorrer |
| 4 | Atender primero el ticket más urgente (v2) | Heap (max-heap) | `insertar` / `extraer_maximo` | O(log n) |

## El heap de la v2

Elegí una sola familia: **heap**.

**La uso porque...** necesito sacar siempre el ticket más urgente sin tener que ordenar todos los pendientes cada vez que atiendo uno. El heap me da el más urgente en O(1) y lo saca en O(log n), que es mucho mejor que recorrer o reordenar toda la lista en cada atención.

Cómo está hecho:

- Es un max-heap binario guardado en un arreglo, programado desde cero con las operaciones de subir y bajar.
- Cada elemento guarda el ticket, su peso de prioridad (BAJA = 1, MEDIA = 2, ALTA = 3) y su orden de llegada.
- Si dos tickets tienen la misma prioridad, sale primero el que llegó antes, así se mantiene lo justo de la cola dentro de cada nivel.
- Los tickets pendientes están a la vez en la cola y en el heap. Cuando uno sale por un lado, lo quito del otro con los métodos `eliminar` de ambas clases (cuestan O(n), lo dejé así por simplicidad). Con eso las dos estructuras nunca se contradicen.

## Cómo funciona el flujo

```
crear_ticket           -> entra a la Cola, a la Tabla Hash (por ID) y al Heap
atender_siguiente      -> sale de la Cola (orden de llegada) y del Heap
atender_por_prioridad  -> [NUEVO] sale del Heap (el más urgente) y de la Cola
resolver_ticket        -> pasa a RESUELTO y se agrega a la Lista (historial)
buscar_ticket(id)      -> consulta directa en la Tabla Hash
```

## Caso límite

Si no hay tickets pendientes y se intenta atender por prioridad (`atender_por_prioridad()`, `ver_proximo_por_prioridad()` o `extraer_maximo()` del heap), se lanza un `HeapVacioError` con un mensaje claro, en vez de un error raro de índice. Está probado en `tests/test_limites.py`.

## Estructura del proyecto

```
sis211-proyecto2026/
├── README.md
├── src/
│   ├── __init__.py
│   ├── ticket.py               # Clase Ticket
│   ├── cola_soporte.py         # Cola FIFO con nodos enlazados (+ eliminar en la v2)
│   ├── tabla_hash_tickets.py   # Tabla Hash con encadenamiento
│   ├── heap_prioridad.py       # NUEVO: max-heap de prioridad
│   └── sistema_soporte.py      # Clase principal y demo (ahora usa el heap)
└── tests/
    ├── __init__.py
    ├── test_sistema.py         # Pruebas de la v1, sin cambios
    ├── test_heap.py            # NUEVO: pruebas del heap y su integración
    └── test_limites.py         # Caso límite: heap vacío
```

## Cómo ejecutarlo

Necesita Python 3.8 o más y no usa librerías externas. Desde la carpeta raíz del proyecto:

```bash
# Demo
python -m src.sistema_soporte

# Pruebas
python -m unittest discover -s tests -t . -v
```

## Ejemplo de uso

```python
from src.sistema_soporte import SistemaSoporte

s = SistemaSoporte()
s.crear_ticket("Olvidé mi contraseña", "Correo", "Luis Rojas", "BAJA")
s.crear_ticket("Servidor caído", "Producción", "Jefe TI", "ALTA")

urgente = s.atender_por_prioridad()   # TCK-0002 (ALTA), aunque llegó después
s.resolver_ticket(urgente.id_ticket, "Se reinició el servicio.")
print(s.listar_pendientes_por_prioridad())
print(s.estadisticas())
```

## Lo que le falta (mejoras futuras)

- Los datos solo se guardan en memoria, no hay archivos ni base de datos.
- Solo se usa por código o por la demo de consola, no tiene interfaz.
- Un ticket BAJA podría esperar muchísimo si siempre llegan urgentes. Una mejora sería subirle la prioridad con el tiempo.
