# Diseño del Modelo de Datos: Evidencia y Cadena de Custodia

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP    
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 9   
**Versión:** 0.3 — 6 de diciembre de 2026  
**Estado:** diseño contrastado con SQL aprobado; incorpora acuerdos E3, E5 y E7 del 6 de diciembre de 2026 y revisión estática E8. Persistencia de metadatos de plantilla y demás adecuaciones de aplicación pendientes de homologación, implementación y pruebas.  
**Migración SQL:** [V202611250401__eq04_capturista_evidencias.sql](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql)  
**Motor de BD:** PostgreSQL 16 (compatible con `JSONB`, `INET`, índices `GIN` y triggers PL/pgSQL)  


---

## 1. Decisiones de diseño y alineación con el esquema central

El modelo del Módulo Capturista se integra con las tablas comunes `usuarios` (Equipo 2), `casos` y `asignaciones_caso` (Equipo 3), y escribe eventos desde la aplicación en `bitacora_auditoria` (Equipo 1):

- **Convención de nombres:** `snake_case` en español y prefijo `cap_` para las tablas auxiliares propias del módulo (`cap_tipos_entidad`, `cap_archivos_evidencia`, `cap_cadena_custodia`, `cap_relaciones_evidencia`, `cap_etiquetas`, `cap_evidencias_etiquetas`), manteniendo `evidencias` como tabla principal compartida.
- **Sin borrado físico (`RF-04.05`):** Baja lógica mediante `activo = FALSE`. Los triggers `trg_evidencias_sin_borrado` (bloquea `DELETE` en `evidencias`) y `trg_custodia_solo_insercion` (bloquea `UPDATE` y `DELETE` en `cap_cadena_custodia`) protegen contra DELETE de filas de evidencias y UPDATE/DELETE de filas de custodia en operaciones ordinarias. No garantizan por sí solos integridad forense completa: la aplicación debe registrar movimientos y restringir privilegios de BD; operaciones privilegiadas como TRUNCATE no quedan cubiertas por estos triggers.
- **Modelo híbrido (`RF-04.02`, `RF-04.08`):** Columnas fijas para procedencia y versionamiento (`fuente`, `herramienta`, `fecha_obtencion`, `version`) combinadas con `atributos` (`JSONB` con índice `GIN`) y catálogo dinámico en `cap_tipos_entidad`.
- **Trazabilidad de la definición (`RF-04.08`):** E5 solicita conservar la identidad y versión de la plantilla utilizada; E4 acepta este requisito. Es independiente de la versión de evidencia. El SQL aprobado no contiene columnas de plantilla; se propone reutilizar JSONB con metadatos reservados, sujeto a validación interna (sección 3.6). No se modifica el esquema físico.

---

## 2. Diagrama Entidad-Relación (Mermaid)

```mermaid
erDiagram
    usuarios ||--o{ asignaciones_caso : "asignado"
    usuarios ||--o{ asignaciones_caso : "asigna"
    casos ||--o{ asignaciones_caso : "asigna"
    usuarios ||--o{ cap_evidencias_etiquetas : "etiqueta"
    usuarios |o--o{ bitacora_auditoria : "identifica"
    casos ||--o{ evidencias : "contiene"
    cap_tipos_entidad ||--o{ evidencias : "tipifica"
    usuarios ||--o{ evidencias : "captura"
    evidencias ||--o{ cap_archivos_evidencia : "adjunta"
    usuarios ||--o{ cap_archivos_evidencia : "carga"
    evidencias ||--o{ cap_cadena_custodia : "registra"
    usuarios ||--o{ cap_cadena_custodia : "ejecuta"
    evidencias ||--o{ cap_relaciones_evidencia : "origen"
    evidencias ||--o{ cap_relaciones_evidencia : "destino"
    usuarios ||--o{ cap_relaciones_evidencia : "crea"
    evidencias ||--o{ cap_evidencias_etiquetas : "tiene"
    cap_etiquetas ||--o{ cap_evidencias_etiquetas : "clasifica"

    asignaciones_caso {
        int id_asignacion PK
        int id_caso FK
        int id_usuario FK
        varchar rol_en_caso
        timestamptz fecha_asignacion
        int id_usuario_asigno FK
        boolean activo
    }

    bitacora_auditoria {
        bigint id_bitacora PK
        timestamptz fecha_evento
        int id_usuario FK
        varchar modulo
        varchar accion
        varchar entidad
        varchar id_entidad
        int id_caso
        jsonb detalle
        inet ip_origen
    }

    cap_tipos_entidad {
        int id_tipo_entidad PK
        varchar clave UK
        varchar nombre
        text descripcion
        jsonb atributos
        boolean requiere_archivo
        boolean activo
    }

    evidencias {
        int id_evidencia PK
        int id_caso FK
        int id_tipo_entidad FK
        varchar valor_principal
        jsonb atributos
        varchar fuente
        varchar herramienta
        timestamptz fecha_obtencion
        int id_capturista FK
        text notas
        int version
        boolean activo
        timestamptz fecha_registro
        timestamptz fecha_ultima_modificacion
    }

    cap_archivos_evidencia {
        int id_archivo PK
        int id_evidencia FK
        varchar nombre_original
        varchar clave_almacenamiento UK
        varchar tipo_mime
        bigint tamano_bytes
        char hash_sha256
        int id_usuario_carga FK
        timestamptz fecha_carga
        boolean activo
    }

    cap_cadena_custodia {
        bigint id_movimiento PK
        int id_evidencia FK
        varchar accion
        int version
        jsonb datos_anteriores
        jsonb datos_nuevos
        text motivo
        int id_usuario FK
        inet ip_origen
        timestamptz fecha_movimiento
    }

    cap_relaciones_evidencia {
        int id_relacion PK
        int id_evidencia_origen FK
        int id_evidencia_destino FK
        varchar tipo_relacion
        text descripcion
        int id_usuario FK
        timestamptz fecha_registro
        boolean activo
    }

    cap_etiquetas {
        int id_etiqueta PK
        varchar nombre UK
        varchar color
    }

    cap_evidencias_etiquetas {
        int id_evidencia PK,FK
        int id_etiqueta PK,FK
        int id_usuario FK
        timestamptz fecha_registro
    }
```

---

El diagrama incluye las siete tablas propias y las dependencias relevantes de otros equipos. `bitacora_auditoria.id_caso` es una referencia lógica, no una FK. `usuarios` y `casos` se representan como entidades externas, sin duplicar su diccionario completo. El diagrama permanece idéntico al esquema aprobado: no representa una FK a plantillas E5, columnas nuevas ni una tabla de versiones de plantilla propia de E4. La referencia a la definición de E5 es lógica y su representación persistente aún no está aprobada.

## 3. Diccionario de Datos (Tablas definidas en `V202611250401`)

### 3.1 `cap_tipos_entidad`
Catálogo de los 12 tipos de entidad OSINT y la definición JSONB de los campos del formulario dinámico.

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_tipo_entidad` | `SERIAL` | `PRIMARY KEY` | Identificador del tipo de entidad. |
| `clave` | `VARCHAR(30)` | `NOT NULL UNIQUE` | Clave en mayúsculas (`PERSONA`, `ALIAS`, `CORREO`, `TELEFONO`, `DOMINIO`, `IP`, `PERFIL_RED_SOCIAL`, `UBICACION`, `ORGANIZACION`, `VEHICULO`, `IMAGEN`, `DOCUMENTO`). |
| `nombre` | `VARCHAR(60)` | `NOT NULL` | Nombre legible en español. |
| `descripcion` | `TEXT` | `NULL` | Descripción breve del tipo. |
| `atributos` | `JSONB` | `NOT NULL DEFAULT '[]'` | Arreglo de definición de campos (`nombre`, `etiqueta`, `tipo`, `requerido`, `principal`, `opciones`). |
| `requiere_archivo` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | `TRUE` para `IMAGEN` y `DOCUMENTO`. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Indica si el tipo está habilitado. |

### 3.2 `evidencias`
Tabla principal de hallazgos OSINT por caso (`RF-04.02`, `RF-04.03`, `RF-04.05`).

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_evidencia` | `SERIAL` | `PRIMARY KEY` | Identificador único de la evidencia. |
| `id_caso` | `INT` | `NOT NULL`, FK → `casos(id_caso) ON DELETE RESTRICT` | Expediente al que pertenece. |
| `id_tipo_entidad` | `INT` | `NOT NULL`, FK → `cap_tipos_entidad(id_tipo_entidad)` | Tipo de entidad OSINT. |
| `valor_principal` | `VARCHAR(500)` | `NOT NULL` | Dato principal extraído para listados y búsqueda. |
| `atributos` | `JSONB` | `NOT NULL DEFAULT '{}'` | Valores específicos de la entidad (índice `GIN`). Posible contenedor de metadatos reservados de plantilla según propuesta de sección 3.6; SQL no los exige ni valida. |
| `fuente` | `VARCHAR(300)` | `NOT NULL` | Origen del dato (`RF-04.03`). |
| `herramienta` | `VARCHAR(150)` | `NOT NULL` | Herramienta OSINT o método empleado (`RF-04.03`). |
| `fecha_obtencion` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (<= fecha_registro + 1 day)` | Fecha y hora en que se obtuvo el dato. |
| `id_capturista` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Usuario autenticado que dio de alta el registro (CAPTURISTA autorizado o ADMINISTRADOR). No se sustituye por el usuario que lo modifica posteriormente. |
| `notas` | `TEXT` | `NULL` | Observaciones adicionales. |
| `version` | `INT` | `NOT NULL DEFAULT 1` | Versión de la evidencia, no de la plantilla. Inicial 1; incrementos de edición y baja controlados en aplicación, no por trigger. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Bandera de baja lógica (`FALSE` = dada de baja). |
| `fecha_registro` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Fecha/hora de alta en BD. |
| `fecha_ultima_modificacion` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Actualizada por trigger `trg_evidencias_modificacion`. |

### 3.3 `cap_archivos_evidencia`
Metadatos e integridad SHA-256 de archivos adjuntos almacenados fuera de carpetas públicas (`RF-04.04`).

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_archivo` | `SERIAL` | `PRIMARY KEY` | Identificador del archivo adjunto. |
| `id_evidencia` | `INT` | `NOT NULL`, FK → `evidencias(id_evidencia) ON DELETE RESTRICT` | Evidencia asociada. |
| `nombre_original` | `VARCHAR(255)` | `NOT NULL` | Nombre original sanitizado por la aplicación. |
| `clave_almacenamiento` | `VARCHAR(300)` | `NOT NULL UNIQUE` | Clave relativa privada bajo `EVIDENCIAS_DIR` (`/data/evidencias` en la plataforma central). No es una URL pública. |
| `tipo_mime` | `VARCHAR(100)` | `NOT NULL` | Tipo MIME que debe validar la aplicación; SQL solo exige un valor no nulo. |
| `tamano_bytes` | `BIGINT` | `NOT NULL`, `CHECK (tamano_bytes > 0)` | Tamaño exacto en bytes. |
| `hash_sha256` | `CHAR(64)` | `NOT NULL`, `CHECK (~ '^[0-9a-f]{64}$')` | Huella SHA-256 en hexadecimal minúsculas. |
| `id_usuario_carga` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Usuario que cargó el archivo. |
| `fecha_carga` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Marca temporal de carga. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Bandera de estado. |

### 3.4 `cap_cadena_custodia`
Bitácora inmutable (solo inserción mediante `trg_custodia_solo_insercion`) de cada evento sobre una evidencia (`RF-04.05`).

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_movimiento` | `BIGSERIAL` | `PRIMARY KEY` | Identificador secuencial del evento. |
| `id_evidencia` | `INT` | `NOT NULL`, FK → `evidencias(id_evidencia) ON DELETE RESTRICT` | Evidencia afectada. |
| `accion` | `VARCHAR(30)` | `NOT NULL`, `CHECK` | `ALTA`, `MODIFICACION`, `BAJA_LOGICA`, `CARGA_ARCHIVO`, `DESCARGA_ARCHIVO`, `VERIFICACION_HASH`, `RELACION`, `BAJA_RELACION`, `ETIQUETA`, `QUITAR_ETIQUETA`. |
| `version` | `INT` | `NOT NULL` | Versión de la evidencia al momento del movimiento. |
| `datos_anteriores` | `JSONB` | `NULL` | Instantánea previa al cambio. |
| `datos_nuevos` | `JSONB` | `NULL` | Instantánea posterior al cambio. |
| `motivo` | `TEXT` | `NULL` | Justificación del movimiento; obligatoria en modificación y bajas según el contrato de aplicación, aunque SQL admite NULL. |
| `id_usuario` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Usuario que ejecutó la acción. |
| `ip_origen` | `INET` | `NULL` | Dirección IP válida del cliente (si aplica). |
| `fecha_movimiento` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Marca temporal exacta del evento. |

### 3.5 Relaciones y etiquetas (RF-04.06)
#### 3.5.1 `cap_relaciones_evidencia`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| id_relacion | SERIAL | PK | Identificador de relación. |
| id_evidencia_origen | INT | NOT NULL, FK → evidencias | Extremo de origen. |
| id_evidencia_destino | INT | NOT NULL, FK → evidencias | Extremo de destino; distinto del origen. |
| tipo_relacion | VARCHAR(50) | NOT NULL | Tipo semántico de relación. |
| descripcion | TEXT | NULL | Descripción opcional. |
| id_usuario | INT | NOT NULL, FK → usuarios | Usuario que crea la relación. |
| fecha_registro | TIMESTAMPTZ | NOT NULL DEFAULT CURRENT_TIMESTAMP | Fecha de alta. |
| activo | BOOLEAN | NOT NULL DEFAULT TRUE | Baja lógica de la relación. |

`ck_rel_distintas` prohíbe autorrelaciones. El índice único parcial `uk_rel_activa` utiliza LEAST(origen,destino), GREATEST(origen,destino), tipo_relacion WHERE activo. Así, A→B y B→A del mismo tipo no pueden coexistir activas; se conserva la dirección registrada para visualización. Tipos distintos pueden coexistir. La aplicación debe validar mismo caso, evidencias activas y permisos, y convertir conflictos de unicidad concurrentes en HTTP 409. La baja lógica permite una nueva relación futura.

#### 3.5.2 `cap_etiquetas`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| id_etiqueta | SERIAL | PK | Identificador. |
| nombre | VARCHAR(40) | NOT NULL UNIQUE | Nombre del catálogo. |
| color | VARCHAR(20) | NOT NULL DEFAULT 'cyan' | Color para interfaz; opciones según contrato. |

#### 3.5.3 `cap_evidencias_etiquetas`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| id_evidencia | INT | NOT NULL, PK compuesta, FK → evidencias | Evidencia etiquetada. |
| id_etiqueta | INT | NOT NULL, PK compuesta, FK → cap_etiquetas | Etiqueta asignada. |
| id_usuario | INT | NOT NULL, FK → usuarios | Usuario que asigna. |
| fecha_registro | TIMESTAMPTZ | NOT NULL DEFAULT CURRENT_TIMESTAMP | Fecha de asignación. |

La PK compuesta impide duplicar una etiqueta en una evidencia. Retirar una etiqueta elimina únicamente la asociación (no la evidencia ni el catálogo de etiquetas); debe registrar QUITAR_ETIQUETA en custodia. La tabla puente no tiene columna activo. Normalización de nombre, paleta de colores y permisos se controlan en la aplicación. La política de visibilidad del catálogo compartido de nombres de etiquetas sigue pendiente de decisión interna; no revelar asociaciones ni conteos de casos no autorizados. Las FK sin ON DELETE explícito conservan el comportamiento NO ACTION de PostgreSQL.


### 3.6 Trazabilidad de plantillas E5: requisito acordado y diseño candidato

**Separación de conceptos.** El identificador de tipo E4 permanece en `id_tipo_entidad`; `evidencias.version` y `cap_cadena_custodia.version` representan la versión de la evidencia, no la versión de una plantilla. E5 confirmó conservar su versión de definición. El catálogo v0.3 y HU-10/CA-08 establecen conservar también el identificador de la plantilla efectivamente utilizada y distinguir el catálogo local. No se crea una FK entre módulos ni se duplica el registro analítico de E5.

| Dato lógico | Significado | Fuente confiable |
| --- | --- | --- |
| origen | Definición E5, catálogo local o procedencia histórica no acreditada | Backend E4 |
| id de plantilla | Identificador real de la definición aplicada | Respuesta autenticada de E5 |
| versión de plantilla | Versión efectiva usada al validar la evidencia | Respuesta autenticada de E5, verificada al guardar |
| versión de evidencia | Revisión de la evidencia, con incrementos según reglas de custodia | Backend E4; columna version vigente |

**Propuesta de persistencia (pendiente de Arturo; no es una estructura física aprobada).** Aprovechar el JSONB existente con una clave reservada `_plantilla`, cuyo contenido no forma parte de los campos editables. Ejemplo ficticio, solo para discutir el diseño; id y version no fijan los tipos exactos de la API E5, pendientes de revisar con su YAML:

```json
{
  "nombre_completo": "Persona ficticia",
  "_plantilla": {
    "origen": "EQUIPO_5",
    "id": "persona-demo",
    "version": 1
  }
}
```

Para una captura nueva con catálogo local, se propone `"_plantilla": {"origen": "CATALOGO_LOCAL"}`, sin inventar identificador ni versión de E5. Una evidencia anterior sin metadatos conserva sus datos; ausencia de la clave significa procedencia no acreditada, no prueba de uso del catálogo local. No ejecutar relleno masivo retroactivo ni modificar la custodia histórica.

Reglas necesarias si se aprueba esta representación:

- Separar atributos de negocio y metadatos reservados antes de validar, renderizar, buscar o serializar. Rechazar intentos de introducir/sobrescribir la clave desde atributos del cliente; cualquier referencia de formulario que se acuerde en OpenAPI se verifica independientemente contra la definición autorizada.
- Evitar pérdida de metadatos al sustituir el JSONB de atributos durante una edición. Mantener la identidad de la definición usada, salvo cambio explícito, autorizado, validado y trazado mediante los movimientos existentes.
- Al consultar/entregar contenido a E9 o E7, tratar los metadatos como internos por defecto; definir exposición explícita solo si existe una necesidad autorizada. Las vistas E7, que consumen JSONB directamente, deben comprobarse antes de adoptar esta representación, para no divulgar la clave reservada ni interferir con sus máscaras. Coordinar compatibilidad sin habilitar consumo directo E4.
- La búsqueda por atributos debe seguir consultando los valores de negocio, sin generar coincidencias por identificadores técnicos de plantilla ni alterar filtros o totales. El índice GIN actual puede contener la clave reservada; no garantiza separación ni autorización por sí mismo.
- Registrar el origen y referencia efectiva en el estado inicial de custodia de una captura; una modificación ordinaria preserva esa referencia. Si se acuerda cambiar la definición, guardar antes/después en MODIFICACION con motivo y nueva versión de evidencia, en la misma transacción que la auditoría; no añadir una acción al CHECK.
- Una opción alternativa es usar metadatos explícitos separados del JSONB de negocio mediante una migración complementaria coordinada con E1. No se elige ni se implementa esta alternativa en v0.3.

**Cambios de definición e históricos.** El backend consultará las rutas E5 acordadas con JWT, comprobará identidad, versión y compatibilidad de la definición, y detectará si la plantilla cambia entre presentación y guardado. No guardar silenciosamente con otra definición ni aceptar versiones arbitrarias del cliente. La estrategia de recarga/conflicto, la conservación de una instantánea de definición y el mecanismo para obtener versiones históricas siguen pendientes; guardar id/version por sí solo no permite reconstruir todos los campos antiguos. Mantener lectura de evidencias históricas y evitar ediciones destructivas; si no es posible validar una edición compatible, no modificar ni generar falsa trazabilidad. Los cambios deben integrarse en el mismo servicio de validación y custodia compartido. Ver CAT-11, CAT-12 y HU-10/CA-08–CA-09.

---

## 4. Operaciones de API previstas (prefijo `/api/v1/capturista`)

Inventario del contrato de trabajo `docs/04_integracion/openapi_eq04.json` (v1.1.0 publicada; revisión objetivo v1.2.0, Tarea 13). No equivale a rutas ya integradas en main. Las rutas E5 son dependencias de consumo externas a E4; no se duplican como endpoints propios.

| Método | Ruta | Propósito |
| :---: | :--- | :--- |
| `GET` | `/api/v1/capturista/casos-asignados` | Casos con asignación activa para CAPTURISTA; acceso global del administrador (`RF-04.01`). |
| `GET` | `/api/v1/capturista/tipos-entidad` | Catálogo de 12 entidades y sus `campos` normalizados; referencia verificable de definición a concretar en v1.2.0 (`RF-04.02`, `RF-04.08`). |
| `GET` | `/api/v1/capturista/tipos-relacion` · `/etiquetas` | Catálogos auxiliares de relaciones y etiquetas. |
| `GET` / `POST` | `/api/v1/capturista/casos/{id_caso}/evidencias` | Búsqueda paginada, con `incluir_contenido` opcional para atributos y notas autorizados (`RF-04.07`, E9), y alta de evidencia (`RF-04.02`, `RF-04.03`). |
| `GET` / `PUT` | `/api/v1/capturista/evidencias/{id_evidencia}` | Detalle completo y modificación versionada con `motivo` (`RF-04.05`). |
| `PATCH` | `/api/v1/capturista/evidencias/{id_evidencia}/baja` | Baja lógica con `motivo` obligatorio (`RF-04.05`). |
| `GET` | `/api/v1/capturista/evidencias/{id_evidencia}/custodia` | Historial inmutable de cadena de custodia (`RF-04.05`); lectura INVESTIGADOR autorizado y auditada. |
| `POST` | `/api/v1/capturista/evidencias/{id_evidencia}/archivos` | Carga segura de archivo con SHA-256 (`RF-04.04`). |
| `GET` | `/api/v1/capturista/archivos/{id_archivo}/verificacion` | Verificación de integridad SHA-256 (`RF-04.04`); incluye INVESTIGADOR autorizado. |
| `GET` | `/api/v1/capturista/archivos/{id_archivo}/descarga` | Descarga autenticada con validación SHA-256 y `X-Hash-SHA256`; incluye INVESTIGADOR autorizado. |
| `POST` | `/api/v1/capturista/evidencias/{id_evidencia}/relaciones` | Crear relación entre dos evidencias del mismo caso (`RF-04.06`). |
| `PATCH` | `/api/v1/capturista/relaciones/{id_relacion}/baja` | Baja lógica de relación con `motivo` (`RF-04.06`). |
| `GET` | `/api/v1/capturista/casos/{id_caso}/grafo` | Nodos y aristas para visualización de grafo (`RF-04.06`). |
| `POST` / `DELETE` | `/api/v1/capturista/evidencias/{id_evidencia}/etiquetas[/{id_etiqueta}]` | Asignar o retirar etiquetas (`RF-04.06`). |
| `GET` | `/api/v1/capturista/casos/{id_caso}/resumen` | Resumen de evidencia por caso para el **Equipo 3**. |
| `GET` | `/api/v1/capturista/estadisticas` | Estadísticas propias previstas; E8 consumirá tablas compartidas directamente. |

---

## 5. Dependencias compartidas y adecuaciones de integración

| Propietario | Tabla o recurso | Uso de E4 |
| --- | --- | --- |
| E1 | bitacora_auditoria | Insertar eventos de alta, modificación, baja, lecturas sensibles y demás acciones relevantes. |
| E1 | get_db, Base, EVIDENCIAS_DIR | Reutilizar sesión, base ORM y almacenamiento compartidos. |
| E2 | usuarios, roles | Identidad y rol general vigente; no duplicar cuentas ni contraseñas. |
| E2 | credenciales_servicio | Validación por dependencia compartida, no almacenar claves en tablas E4. |
| E3 | casos | Consultar estatus, folio y datos de contexto. |
| E3 | asignaciones_caso | Comprobar asignación activa y rol_en_caso. |
| E5 | GET /api/v1/plantillas y GET /api/v1/plantillas/{id} | Consultar listado (filtros tipo_entidad y activa) y definición con JWT, normalizar campos y conservar identidad/versión efectivas; fallback local autorizado. E5 referencia id_evidencia sin duplicar binarios ni custodia. YAML exacto e implementación pendientes de comprobar. |
| E7 | Permisos y vistas de consulta | Acuerdo mutuo: sin consumo directo de API E4 en esta fase; CONSULTOR denegado directamente. E7 consulta mediante sus vistas y API /api/v1/consultor/*; comprobar compatibilidad si se aprueban metadatos reservados JSONB. |
| E8 | evidencias, cap_tipos_entidad, cap_archivos_evidencia | Lectura directa de registros activos; adecuación verificada estáticamente en PR #22 (b9ebd471), no prueba integrada. |
| E9 | API E4 | Consulta paginada autorizada con JWT + API Key evidencias:leer; sin nuevas tablas propias. |
| E10 | Resumen | Consumo pospuesto; no requiere nuevas tablas. |

### 5.1 Usuarios, asignaciones y autorización

La migración de E2 conserva usuarios.id_usuario SERIAL, pero requiere usuario, nombre, password_hash e id_rol, entre otros campos. No insertar usuarios provisionales únicamente con el ID. Los tres roles generales son ADMINISTRADOR, CAPTURISTA y CONSULTOR. INVESTIGADOR es contextual y SERVICIO no es un rol de usuario.

La tabla de E3 tiene id_asignacion, id_caso, id_usuario, rol_en_caso, fecha_asignacion, id_usuario_asigno y activo. Su FK al caso es RESTRICT y el índice único parcial permite reasignar después de una baja. No crear una segunda tabla de asignaciones.

- ADMINISTRADOR: lectura y escritura global según estatus; sin exigir asignación.
- CAPTURISTA: asignación activa para lectura; asignación CAPTURISTA activa para escritura.
- INVESTIGADOR contextual con rol general CAPTURISTA y asignación activa: lectura/análisis del caso, consulta de custodia, verificación SHA-256 y descarga autorizada, aprobadas por E3. No otorga escritura; registrar las operaciones sensibles con actor real.
- CONSULTOR: denegar acceso directo a rutas E4 incluso con asignación INVESTIGADOR, por acuerdo con E7. Su consulta se realiza mediante las vistas y API propias E7, bajo su política de permisos, vigencia y máscaras.
- ABIERTO y EN INVESTIGACION permiten escritura autorizada; EN PAUSA y CERRADO no permiten mutar evidencia, archivos, relaciones o etiquetas. El registro de auditoría y custodia de lecturas autorizadas sigue siendo necesario, aunque el caso sea de solo lectura.

E1 publicó la interfaz provisional obtener_usuario_actual y requerir_api_key en app.auth_jwt. Se utilizará en pruebas controladas; la autenticación definitiva de E2 consultará el rol vigente en BD. El ID autenticado se utiliza para FK y auditoría; no aceptar IDs de autoría enviados por el cliente. No habilitar la simulación de administrador ni claves de desarrollo en producción.

### 5.2 Homologación ORM

| Tabla propia | Modelo SQLAlchemy a integrar |
| --- | --- |
| cap_tipos_entidad | TipoEntidad |
| evidencias | Evidencia |
| cap_archivos_evidencia | ArchivoEvidencia |
| cap_cadena_custodia | MovimientoCustodia |
| cap_relaciones_evidencia | RelacionEvidencia |
| cap_etiquetas | Etiqueta |
| cap_evidencias_etiquetas | EvidenciaEtiqueta |

Los siete modelos de la implementación independiente constituyen una base, no un reemplazo de app.models central. Incorporar los modelos propios en backend/app/models.py, reutilizar Caso, AsignacionCaso y BitacoraAuditoria, y coordinar el mapeo Usuario con E1/E2 (en la revisión central f632e45 no está definido como clase). Las FK, tipos, restricciones y valores por defecto deben seguir el SQL aprobado; no generar tablas comunes con create_all desde E4.

Observaciones de revisión estática: el modelo central BitacoraAuditoria usa Integer para id_bitacora, mientras la migración E1 declara BIGSERIAL; el ORM central usa VARCHAR(30) para rol_en_caso y SQL E3 VARCHAR(20). El ORM independiente E4 también omite algunas FK y usa String(64) para hash_sha256. Estas diferencias requieren homologación/coordinación, no cambios unilaterales de tablas ajenas. La copia grupal de la migración anterior debe sustituirse por la aprobada antes de la consolidación.

---

## 6. Cadena de custodia, auditoría e integridad

### 6.1 Diferencia entre los dos registros

| Aspecto | cap_cadena_custodia (E4) | bitacora_auditoria (E1) |
| --- | --- | --- |
| Finalidad | Historial de una evidencia y sus operaciones | Trazabilidad institucional transversal |
| Identificador | id_movimiento BIGSERIAL | id_bitacora BIGSERIAL |
| Identidad | id_usuario obligatorio | id_usuario admite NULL para eventos sin identidad; E4 registra actor autenticado |
| Contexto | id_evidencia FK, version | modulo='CAPTURISTA', accion, entidad, id_entidad como texto, id_caso |
| Datos | datos_anteriores, datos_nuevos, motivo | detalle JSONB, mínimo necesario |
| Tiempo / origen | fecha_movimiento, ip_origen INET | fecha_evento, ip_origen INET |
| Protección SQL | trg_custodia_solo_insercion | trg_bitacora_solo_insercion |

Registrar en la bitácora los campos reales indicados; no inventar columnas tipo_evento, tabla_afectada o id_registro. Los alias de compatibilidad del ORM no son columnas físicas. No almacenar JWT, API Keys ni secretos en detalle. La IP será válida o NULL, obtenida de la conexión o de infraestructura de proxy confiable.

### 6.2 Operaciones y movimientos

| Operación | Acción de custodia | Datos mínimos previstos |
| --- | --- | --- |
| Alta | ALTA | Estado inicial, versión de evidencia 1 y actor; incluir referencia efectiva de plantilla si aplica, conforme al diseño pendiente de persistencia. |
| Edición | MODIFICACION | Diferencias antes/después, motivo y nueva versión de evidencia. Conservar referencia de plantilla; si se autoriza cambiar definición, dejar trazabilidad antes/después. |
| Baja lógica | BAJA_LOGICA | Cambio de activo, motivo, versión resultante. |
| Carga | CARGA_ARCHIVO | ID, tamaño, MIME y hash del archivo. |
| Descarga | DESCARGA_ARCHIVO | ID del archivo y resultado de verificación previa. |
| Verificación | VERIFICACION_HASH | Hash esperado/calculado cuando disponible y resultado. |
| Crear relación | RELACION | ID, extremos y tipo; movimientos en ambas evidencias. |
| Baja relación | BAJA_RELACION | Identificador, estado y motivo; movimientos en ambas evidencias. |
| Asignar etiqueta | ETIQUETA | Identificador/nombre y asociación. |
| Quitar etiqueta | QUITAR_ETIQUETA | Identificador/nombre de asociación retirada. |

No se añaden valores al CHECK de accion sin migración acordada. La consulta de detalle, lista con contenido sensible, grafo o historial se registra en la bitácora común según corresponda, sin inventar un nuevo tipo de movimiento de custodia. La consulta de custodia por INVESTIGADOR autorizado registra auditoría; verificación y descarga registran las acciones existentes VERIFICACION_HASH y DESCARGA_ARCHIVO, según resultado, además de auditoría. Las escrituras de estos registros de trazabilidad no habilitan mutaciones sobre evidencias de expedientes de solo lectura. Las lecturas fallidas o hash discrepante deben dejar trazabilidad de seguridad cuando corresponda; no afirmar éxito si la operación fue denegada. Una descarga registrada acredita la entrega iniciada por el servidor, no la recepción completa por el cliente.

### 6.3 Flujo transaccional previsto

1. Autenticar e identificar usuario; consultar caso, asignación, estado y permisos.
2. Validar datos, tipo y operación; para capturas con E5 verificar la definición efectivamente aplicada, detectar cambios de versión y separar los metadatos de los atributos editables. Para mutaciones comprobar estado actual bajo control de concurrencia (bloqueo de fila o estrategia equivalente), revalidando permisos/estatus según el diseño compartido.
3. Aplicar cambio sin borrado físico de la evidencia; conservar estado anterior y nuevo cuando corresponda.
4. Registrar movimiento de custodia y evento de auditoría con la misma sesión de BD.
5. Confirmar la transacción; si falla un registro necesario, revertir el cambio. En archivos, limpiar temporales o compensar almacenamiento si falla la transacción; no afirmar atomicidad entre disco y BD.

El trigger de evidencias solo actualiza fecha_ultima_modificacion. El incremento de version, la obligatoriedad de motivo y el registro de movimientos dependen del backend. Se propone versionar las modificaciones de datos y bajas de la evidencia; las operaciones sobre archivos, relaciones y etiquetas registran la versión vigente, sin incrementar automáticamente la versión de la evidencia. Confirmar esta semántica al consolidar el contrato y las pruebas con Arturo: la implementación grupal previa incrementaba version al adjuntar archivo. No confundir esta decisión interna con el requisito ya acordado de conservar la versión de plantilla E5.

### 6.4 Archivos y verificación SHA-256

El binario se conserva fuera de rutas públicas bajo EVIDENCIAS_DIR, con clave interna única. El límite previsto es 20 MB configurable; aplicar lista de tipos permitidos y validaciones de formato. SQL comprueba tamano_bytes > 0 y la forma hexadecimal minúscula del hash, no el contenido del archivo ni el MIME real. El backend calcula el hash a partir de bytes, nunca confía en un hash del cliente y verifica integridad antes de entregar una descarga. Si el archivo falta o fue alterado, no entregarlo y registrar el resultado. El contrato contempla 410 por archivo ausente, 409 en descarga con hash discrepante y 200 con integro=false en verificación de archivo alterado. Verificar autorización por expediente antes de acceder al disco; INVESTIGADOR autorizado puede verificar y descargar, no cargar. El hash no certifica por sí solo autenticidad de la fuente.

No borrar archivos físicos de evidencias dadas de baja; el acceso normal y las estadísticas excluyen registros inactivos y archivos de evidencia inactiva. Para IMAGEN y DOCUMENTO se distingue captura pendiente de archivo de evidencia completa, sin agregar una columna de estado no aprobada (se deriva de los adjuntos activos válidos).

---

## 7. Restricciones e índices: qué garantiza SQL y qué falta implementar

| Regla | SQL aprobado | Aplicación / pruebas pendientes |
| --- | --- | --- |
| Integridad referencial | PK, FK, RESTRICT explícito en caso, archivo y custodia según diccionario | Permisos, caso activo para escritura, usuario válido y no duplicar tablas |
| Fecha de obtención | CHECK <= fecha_registro + INTERVAL '1 day' | Rechazar fechas futuras estrictamente según requisito; SQL admite tolerancia |
| Atributos dinámicos | JSONB y catálogo de 12 tipos | Validar definición compatible, campos requeridos, arreglos por elemento, equivalencias y valor principal acordado para ALIAS |
| Identidad y versión de plantilla | No hay columnas, FK ni CHECK específicos; JSONB admite objetos | Conservar referencia efectiva de E5 y distinguir catálogo local/histórico; propuesta JSONB reservada no aprobada; proteger metadatos, detectar discrepancias y preservar históricos |
| Versiones y motivos | version DEFAULT 1; motivo nullable | Incremento, control de concurrencia y motivo obligatorio en cambios/bajas |
| Hash y archivo | CHECK de tamaño positivo y formato SHA-256 | Cálculo real, MIME, límite, almacenamiento privado y comprobación antes de descarga |
| Relaciones | CHECK extremos distintos; UNIQUE parcial por par no ordenado y tipo | Mismo caso, extremos activos, custodia y respuesta 409 ante duplicado |
| Etiquetas | UNIQUE nombre; PK compuesta en tabla puente | Normalizar nombre, validar color y permisos, auditar retirada |
| No borrado | Trigger de DELETE en evidencias; triggers UPDATE/DELETE en custodia y bitácora | Evitar otras eliminaciones no autorizadas y limitar privilegios, incluyendo TRUNCATE |

### 7.1 Índices definidos

| Índice | Tabla / columnas | Finalidad |
| --- | --- | --- |
| idx_evid_caso_activo | evidencias (id_caso, fecha_registro DESC) WHERE activo | Listado de evidencias activas por expediente. |
| idx_evid_tipo | evidencias (id_caso, id_tipo_entidad) | Filtrado por tipo y caso. |
| idx_evid_atributos | evidencias GIN (atributos) | Consultas JSONB compatibles con el índice. |
| idx_evid_busqueda_fulltext | evidencias GIN to_tsvector('spanish', valor_principal, fuente, herramienta y notas concatenados) | Búsqueda textual; atributos JSONB no forman parte de este vector. |
| idx_arch_evidencia | cap_archivos_evidencia (id_evidencia) | Archivos por evidencia. |
| idx_arch_hash | cap_archivos_evidencia (hash_sha256) | Búsqueda por huella, no impide hashes iguales. |
| idx_cust_evidencia_fecha | cap_cadena_custodia (id_evidencia, fecha_movimiento DESC) | Historial cronológico. |
| uk_rel_activa | cap_relaciones_evidencia (LEAST, GREATEST, tipo_relacion) WHERE activo | Unicidad de relación activa en ambos sentidos. |

Los índices no acreditan por sí solos rendimiento; revisar planes de ejecución con consultas reales. La búsqueda q con comodines puede no usar el índice fulltext. No añadir índices sin comprobar necesidad.

### 7.2 Consumo de datos por otros módulos

- E3: resumen de evidencias activas por caso, archivos activos asociados a evidencias activas, relaciones activas con extremos activos, última captura, capturistas y desglose por tipo. Evitar multiplicación de filas al combinar archivos y relaciones. Lecturas sensibles aprobadas para INVESTIGADOR autorizado, con auditoría correspondiente.
- E8: consulta directa de evidencias (id_evidencia, id_caso, id_capturista, id_tipo_entidad, herramienta, fecha_registro), cap_tipos_entidad (clave, nombre) y cap_archivos_evidencia (id_archivo, id_evidencia, tipo_mime, hash_sha256, fecha_carga). Aplicar filtros de actividad de ambas tablas. No generar vistas adicionales ni credenciales E4 para E8. PR #22 revisado estáticamente: JOIN de tipos, LEFT JOIN de adjuntos activos, filtro de evidencia activa y COUNT(DISTINCT ...). Su indicador archivos_sha256 cuenta registros, no verificaciones físicas. Comprobar conteos, bajas y rangos de fecha en PI-07/PI-12; no afirmar ejecución o despliegue.
- E9: lista y detalle de evidencias mediante API autorizada. incluir_contenido=true añade atributos y notas sin cambiar el esquema persistente. No entregar clave_almacenamiento ni binarios en esas consultas; separar posibles metadatos reservados de atributos de negocio antes de serializar. La identificación confiable de llamadas delegadas sin clave en rutas compartidas sigue pendiente E2/E9. La clave de servicio no otorga acceso a casos sin permiso.
- E5: las equivalencias se resuelven conforme al catálogo v0.3: ALIAS compuesto cuando se conoce plataforma, usuario solo si se desconoce; campos múltiples como arreglos. Consultar listado/detalle mediante JWT y conservar versión de plantilla. No hay cambio aprobado de semilla ni nuevas columnas; aplicar transformación de aplicación y coordinar cualquier futura migración con E1.
- E7: consumo mediante vistas propias de casos/evidencias y API E7, sin acceso directo a E4 por acuerdo. Si se elige JSONB reservado, validar que las vistas y máscaras excluyan metadatos internos y preserven campos de negocio, incluyendo múltiples; coordinar cualquier ajuste de E7 sin modificar sus archivos unilateralmente.

---

## 8. Verificación prevista y pendientes

| ID | Criterio de aceptación |
| --- | --- |
| MD-01 | Aplicar migraciones centrales en BD de pruebas; comprobar siete tablas, doce claves y FK. |
| MD-02 | Rechazar DELETE de evidencia, UPDATE/DELETE de custodia y bitácora; comprobar privilegios del usuario de aplicación. |
| MD-03 | Rechazar autorrelación y duplicado inverso, incluso bajo concurrencia; impedir relación entre casos en backend. |
| MD-04 | Registrar edición y baja con motivo, versiones, actor real y movimientos; revertir si falla auditoría/custodia. |
| MD-05 | Cargar archivo válido, calcular hash, comprobar alteración y ausencia; verificar limpieza tras error. |
| MD-06 | Validar permisos por rol, asignación y estatus; comprobar que ADMINISTRADOR no escribe en EN PAUSA/CERRADO. INVESTIGADOR activo con rol CAPTURISTA puede consultar custodia, verificar y descargar con trazabilidad; no escribir. CONSULTOR directo denegado incluso con asignación contextual. |
| MD-07 | Verificar resumen E3 y conteos E8 con bajas, relaciones y múltiples archivos sin sobreconteo. |
| MD-08 | Validar contenido autorizado E9 con doble credencial y sin exposición de rutas privadas. |
| MD-09 | Comprobar compatibilidad de atributos previos con formularios dinámicos, equivalencias, ALIAS conocido/desconocido y campos múltiples. |
| MD-10 | Conservar identificador y versión efectiva de plantilla E5 en alta, independientemente de version de evidencia, y registrar referencia en custodia. Identificar capturas locales sin inventar versión E5 y no atribuir origen a históricos sin metadatos. Implementación condicionada al diseño de persistencia. |
| MD-11 | Rechazar manipulación de metadatos, preservar referencia en edición ordinaria y detectar cambio de definición entre formulario y alta; no alterar datos previos ante incompatibilidad. Si se autoriza migrar definición, registrar motivo, antes/después y versión de evidencia; rollback ante fallo de auditoría/custodia. |
| MD-12 | Si se adopta JSONB reservado, probar separación de metadatos y valores de negocio en validación, búsqueda, serialización, E9 y vistas/máscaras E7; no perder atributos históricos ni revelar información interna. Caso condicionado al diseño aprobado. |

Revisión documental basada en SQL y código leído; no se ejecutaron migraciones, pruebas API ni pruebas de concurrencia para esta versión. Pendientes: homologar ORM central y copia grupal de SQL; implementar equivalencias y ALIAS ya acordados; revisar YAML exacto E5 y disponibilidad de rutas/históricos; decidir persistencia de metadatos y protocolo de cambios con Arturo; integrar autenticación E2 y resolver identificación delegada E9; confirmar decisiones internas de versionamiento de archivos, etiquetas, estadísticas, fechas/zona horaria y servicio de custodia; consolidar OpenAPI v1.2.0 y plan de pruebas v0.3. Los permisos de INVESTIGADOR y exclusión de consumo directo CONSULTOR están acordados, pendientes de implementación y pruebas, no de negociación.

## 9. Control de versión y referencias

- v0.1: diseño original del modelo y las rutas.
- v0.2: diccionario ampliado, índice simétrico corregido, dependencias y custodia/auditoría homologadas, criterios de aceptación y límites de garantías SQL.
- v0.3: conserva diagrama físico, siete tablas, índices, diez acciones de custodia y MD-01–MD-09; incorpora acuerdos E3/E5/E7, revisión estática E8, diseño candidato de metadatos de plantilla y MD-10–MD-12. No modifica SQL aprobado.
- [Migración E4 aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql), blob Git 318cf28a80048df378b0e9ff5fb8cb77e1634403.
- [Catálogo v0.3](../02_requerimientos/catalogo_de_tipos_de_entidades.md).
- [Requerimientos e historias v0.3](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md).
- [Alcance v0.2](../01_alcance/Alcance_Modulo4_UDINT_v0.2.docx).
- [Minuta v0.3](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.3.docx).
- [Matriz v0.3](../07_gestion/Matriz_adecuaciones_Equipo4_v0.3.xlsx).
- [Migraciones y ORM centrales, revisión f632e45](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee).
- [Servicio de custodia de la implementación grupal](https://github.com/gatalicto/Modulo-1-Ingenieria-de-software/blob/integracion-equipo4/modulo_4_EQUIPO/modulo_capturista/app/services/custodia.py).

- [OpenAPI E7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/main/docs/eq07_openapi_consultor.yaml), contrato de consulta propio.
- [PR #22 E8](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/22), revisión estática b9ebd471; no evidencia de ejecución.
- [PR #14 E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/14), revisión bd6778e anterior a las nuevas rutas comunicadas; pendiente revisar openapi_plantillas.yaml exacto.

No se modifican tablas, código ni migraciones en esta revisión documental.
