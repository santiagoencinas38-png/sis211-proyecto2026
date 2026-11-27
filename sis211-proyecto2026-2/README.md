# Sistema de Tickets de Soporte (v3)

**Universidad Católica Boliviana "San Pablo" (UCB)**
**Materia:** Estructura de Datos, Proyecto Final (versión v3)
**Dominio:** Sistema de tickets de soporte
**Autor:** Santiago Encinas Jadue
**Branch:** v3

## De qué trata

Es un sistema por consola para manejar solicitudes de soporte. Los tickets se registran, esperan su turno, se atienden, se resuelven y al final quedan guardados en un historial. Además, cualquier ticket se puede buscar al instante por su ID.

En la v1 la prioridad (BAJA, MEDIA, ALTA) solo se guardaba y no servía para nada, porque todo se atendía por orden de llegada. En la v2 se agregó la atención por prioridad usando un heap, manteniendo intacto lo de la v1. En esta **v3** se suma un **grafo dirigido** (`GrafoTickets`) para modelar dependencias, bloqueos y devoluciones/derivaciones entre tickets, sin reescribir la v2.

## Qué cambió respecto a v1 y v2

| | v1 | v2 | v3 |
|---|---|---|---|
| Cómo se atiende | Solo por orden de llegada (`atender_siguiente`) | Por orden de llegada o por prioridad (`atender_por_prioridad`) | Igual que v2 + consulta de dependencias/bloqueos, rutas y ciclos |
| La prioridad | Solo se registraba | Decide quién se atiende primero | Se mantiene como en v2 |
| Estructuras | Cola, Tabla Hash y Lista | Cola, Tabla Hash, Lista y Heap | Cola, Tabla Hash, Lista, Heap y Grafo dirigido |
| Archivos nuevos | | `src/heap_prioridad.py` y `tests/test_heap.py` | `src/grafo_tickets.py` |

Además se ampliaron `src/sistema_soporte.py` (para conectar el grafo al flujo del sistema), `tests/test_limites.py` (con casos límite del grafo) y este `README.md`.

## Ficha de análisis del dominio

| # | Qué necesita el dominio | Estructura | Operación clave | Complejidad |
|---|---|---|---|---|
| 1 | Atender los pendientes en orden de llegada | Cola (FIFO) | `encolar` / `desencolar` | O(1) |
| 2 | Encontrar un ticket por su ID | Tabla Hash | `insertar` / `buscar` | O(1) promedio |
| 3 | Guardar el historial de tickets resueltos | Lista | `append` / recorrido | O(1) agregar, O(n) recorrer |
| 4 | Atender primero el ticket más urgente (v2) | Heap (max-heap) | `insertar` / `extraer_maximo` | O(log n) |
| 5 | Modelar dependencias/bloqueos, caminos y ciclos entre tickets (v3) | Grafo dirigido (lista de adyacencia) | `agregar_conexion` / `hay_camino` / `tiene_ciclo` | O(V + E) |

## El grafo de la v3

Elegí **un grafo dirigido** (`GrafoTickets` en `src/grafo_tickets.py`), implementado en Python puro (sin librerías externas como NetworkX ni bases de datos como Neo4j).

* **Flujo nuevo:** Registrar dependencias o bloqueos entre tickets, verificar si un ticket tiene bloqueos pendientes antes de cerrarse, comprobar si existe un camino dirigido entre dos tickets y detectar ciclos por devoluciones o derivaciones.
* **Qué se une con qué:** Identificadores de tickets (`ticket_id`) unidos mediante aristas dirigidas (`origen -> destino`), donde un ticket puede depender de más de un ticket o formarse devoluciones circulares.
* **Lo uso porque...** en el sistema de tickets un ticket puede ser bloqueado por más de un ticket o devolver/derivar en ciclo, y necesito recorrer las conexiones y verificar caminos o bloqueos pendientes, algo que el heap de severidad de v2 no modela.

Cómo está hecho:

- Representa el grafo como un diccionario de adyacencia donde cada ticket mapea a su lista de destinos/dependencias.
- `hay_camino(inicio, objetivo)` realiza un recorrido en anchura (BFS) con conjunto de visitados para evitar bucles infinitos ante ciclos.
- `tiene_ciclo()` usa un recorrido en profundidad (DFS) con estados (no visitado, visitando, terminado) para detectar ciclos o devoluciones circulares.

## Cómo funciona el flujo
crear_ticket               -> entra a la Cola, a la Tabla Hash (por ID) y al Heap
atender_siguiente          -> sale de la Cola (orden de llegada) y del Heap
atender_por_prioridad      -> sale del Heap (el más urgente) y de la Cola
resolver_ticket            -> pasa a RESUELTO y se agrega a la Lista (historial)
buscar_ticket(id)          -> consulta directa en la Tabla Hash
vincular_dependencia(a, b) -> [NUEVO v3] registra relación dirigida a -> b en el Grafo
puede_cerrar_ticket(...)   -> [NUEVO v3] revisa dependencias directas del ticket
hay_ruta_entre_tickets(...)-> [NUEVO v3] busca camino dirigido en el Grafo
hay_ciclo_en_tickets()     -> [NUEVO v3] detecta ciclos en el Grafo
## Casos límite

- **v2 (heap vacío):** Si no hay tickets pendientes y se intenta atender por prioridad (`atender_por_prioridad()`, `ver_proximo_por_prioridad()` o `extraer_maximo()`), se lanza `HeapVacioError`.
- **v3 (grafo vacío, sin bloqueos y destino sin camino):**
  - Un grafo vacío (`esta_vacio()`) no tiene caminos (`hay_camino()` devuelve `False`) ni ciclos (`tiene_ciclo()` devuelve `False`).
  - Un ticket sin dependencias o bloqueos registrados puede cerrarse (`puede_cerrar_ticket()` devuelve `True`).
  - Consultar un destino al que no se llega (`hay_ruta_entre_tickets()` / `hay_camino()`) devuelve `False` sin fallar.
  - También se cubren ciclos por devolución entre tickets (`hay_ciclo_en_tickets()` devuelve `True`).

Todos estos casos están cubiertos en `tests/test_limites.py`.

## Estructura del proyecto
sis211-proyecto2026/
├── README.md
├── src/
│   ├── init.py
│   ├── ticket.py               # Clase Ticket
│   ├── cola_soporte.py         # Cola FIFO con nodos enlazados (+ eliminar en la v2)
│   ├── tabla_hash_tickets.py   # Tabla Hash con encadenamiento
│   ├── heap_prioridad.py       # Max-heap de prioridad (v2)
│   ├── grafo_tickets.py        # NUEVO v3: grafo dirigido de dependencias/derivaciones
│   └── sistema_soporte.py      # Clase principal y demo (v1 + v2 + v3)
└── tests/
├── init.py
├── test_sistema.py         # Pruebas de la v1, sin cambios
├── test_heap.py            # Pruebas del heap y su integración (v2)
└── test_limites.py         # Casos límite de v2 y v3
## Cómo ejecutarlo

Necesita Python 3.8 o más y no usa librerías externas. Desde la carpeta raíz del proyecto:

```bash
# Demo
python -m src.sistema_soporte

# Pruebas
python -m unittest discover -s tests -t . -v
## Ejemplo de uso

```python
from src.sistema_soporte import SistemaSoporte

s = SistemaSoporte()
s.crear_ticket("Olvidé mi contraseña", "Correo", "Luis Rojas", "BAJA")
s.crear_ticket("Servidor caído", "Producción", "Jefe TI", "ALTA")

urgente = s.atender_por_prioridad()   # TCK-0002 (ALTA), aunque llegó después
s.resolver_ticket(urgente.id_ticket, "Se reinició el servicio.")

# Flujo v3: dependencias entre tickets
s.vincular_dependencia("TCK-0001", "TCK-0002")
print(s.puede_cerrar_ticket("TCK-0001", {"TCK-0002"}))  # True
print(s.hay_ruta_entre_tickets("TCK-0001", "TCK-0002"))  # True