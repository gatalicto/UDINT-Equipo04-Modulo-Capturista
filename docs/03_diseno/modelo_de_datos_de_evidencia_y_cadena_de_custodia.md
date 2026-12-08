# Diseño del Modelo de Datos: Evidencia y Cadena de Custodia

**Proyecto:** Plataforma de Inteligencia UDINT – UPSLP  
**Equipo:** Equipo 4 – Módulo Capturista: casos asignados y evidencia  
**Responsable:** Héctor Josué Gómez Salazar  
**Actividad del cronograma:** Tarea 9  
**Versión:** 0.4 — 7 de diciembre de 2026  
**Estado:** borrador de la tercera actualización documental para revisión del equipo. Esquema físico contrastado con la migración aprobada; diseño lógico actualizado con los acuerdos de integración y la revisión estática Arturo–Moisés del 7 de diciembre. Homologación, consolidación y pruebas pendientes.  
**Migración SQL:** [V202611250401__eq04_capturista_evidencias.sql](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql)  
**Motor de BD:** PostgreSQL 16 (JSONB, INET, índices GIN y triggers PL/pgSQL).  
**Corte de revisión:** repositorio exclusivo E4, `4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e`.

---

## 1. Decisiones de diseño y alineación con el esquema central

El Módulo Capturista se integra con las tablas comunes `usuarios` (E2), `casos` y `asignaciones_caso` (E3), y escribe eventos desde la aplicación en `bitacora_auditoria` (E1). Conserva los ocho RF de la asignación y las doce claves de entidad con 44 campos locales aprobados.

- **Convención de nombres:** `snake_case` en español y prefijo `cap_` en las seis tablas auxiliares propias; `evidencias` permanece como tabla principal compartida.
- **Sin borrado físico (RF-04.05):** baja lógica con `activo = FALSE`. `trg_evidencias_sin_borrado` impide DELETE de filas de evidencia; `trg_custodia_solo_insercion` impide UPDATE/DELETE de movimientos. Estos triggers no garantizan por sí solos integridad forense absoluta ni cubren operaciones privilegiadas como TRUNCATE; se requieren privilegios restringidos, validación y registro transaccional.
- **Modelo híbrido (RF-04.02, RF-04.08):** columnas fijas de procedencia, identidad, estado y versión, combinadas con valores dinámicos en `evidencias.atributos` (JSONB) y definiciones locales en `cap_tipos_entidad.atributos` (JSONB). No confundir ambos campos.
- **Trazabilidad de plantilla:** conservar identidad y versión efectiva de E5 sin confundirlas con `evidencias.version`. El diseño lógico interno utiliza la clave reservada `_plantilla` en el JSONB de evidencias; ya existe un candidato de aplicación. El SQL no exige esa clave ni la valida. No se añaden columnas, tablas, índices, FK o valores al CHECK de custodia.
- **Homologación:** una sola implementación de E4 sobre la infraestructura común de E1/E2; se conservan rutas y contratos existentes mientras se preparan OpenAPI v1.3.0 y plan de pruebas v0.4. La presencia de archivos candidatos en GitHub no acredita que estén montados en la aplicación central.

**Criterio de lectura:** las tablas y restricciones de las secciones 2 y 3 describen SQL aprobado. Las reglas lógicas son objetivos de aplicación; se distingue lo acordado, lo candidato/verificado estáticamente, lo reportado por compañeros y lo condicionado. No se certifica ejecución por inspección de código.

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

El diagrama físico se conserva de v0.3. Incluye siete tablas propias y dependencias externas; `bitacora_auditoria.id_caso` es referencia lógica, no FK. No representa FK a plantillas E5 ni tabla de versiones propia. `usuarios` y `casos` son entidades externas; sus diccionarios completos corresponden a sus propietarios.

## 3. Diccionario de Datos (Tablas definidas en `V202611250401`)

### 3.1 `cap_tipos_entidad`

Catálogo de los 12 tipos de entidad OSINT y definición JSONB de campos locales.

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_tipo_entidad` | `SERIAL` | `PRIMARY KEY` | Identificador del tipo. |
| `clave` | `VARCHAR(30)` | `NOT NULL UNIQUE` | `PERSONA`, `ALIAS`, `CORREO`, `TELEFONO`, `DOMINIO`, `IP`, `PERFIL_RED_SOCIAL`, `UBICACION`, `ORGANIZACION`, `VEHICULO`, `IMAGEN`, `DOCUMENTO`. |
| `nombre` | `VARCHAR(60)` | `NOT NULL` | Nombre legible en español. |
| `descripcion` | `TEXT` | `NULL` | Descripción breve del tipo. |
| `atributos` | `JSONB` | `NOT NULL DEFAULT '[]'` | Arreglo de definiciones locales (`nombre`, `etiqueta`, `tipo`, `requerido`, `principal`, `opciones`). No almacena los valores de una evidencia ni `_plantilla`. |
| `requiere_archivo` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | `TRUE` para `IMAGEN` y `DOCUMENTO`. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Tipo habilitado. |

### 3.2 `evidencias`

Tabla principal de hallazgos OSINT por caso (RF-04.02, RF-04.03, RF-04.05).

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_evidencia` | `SERIAL` | `PRIMARY KEY` | Identificador único de la evidencia. |
| `id_caso` | `INT` | `NOT NULL`, FK → `casos(id_caso) ON DELETE RESTRICT` | Expediente al que pertenece; se obtiene de ruta autorizada en alta, no de atributos. |
| `id_tipo_entidad` | `INT` | `NOT NULL`, FK → `cap_tipos_entidad(id_tipo_entidad)` | Tipo E4; no es ID de plantilla E5 ni se cambia durante edición ordinaria. |
| `valor_principal` | `VARCHAR(500)` | `NOT NULL` | Dato principal semántico derivado por backend para listados/búsqueda. |
| `atributos` | `JSONB` | `NOT NULL DEFAULT '{}'` | Valores específicos de entidad (GIN) y metadatos reservados `_plantilla` según diseño lógico de 3.6. SQL no exige ni valida la estructura interna. |
| `fuente` | `VARCHAR(300)` | `NOT NULL` | Origen del dato (RF-04.03). |
| `herramienta` | `VARCHAR(150)` | `NOT NULL` | Herramienta OSINT o método empleado. |
| `fecha_obtencion` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (fecha_obtencion <= fecha_registro + INTERVAL '1 day')` | Fecha/hora de obtención del dato, no fecha de captura del sistema. |
| `id_capturista` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Autor autenticado del alta (CAPTURISTA autorizado o ADMINISTRADOR); no se sustituye por el actor de una edición. |
| `notas` | `TEXT` | `NULL` | Observaciones adicionales; límite de aplicación 5000. |
| `version` | `INT` | `NOT NULL DEFAULT 1` | Versión de evidencia, independiente de plantilla; incrementos según 6.3, no por trigger. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | `FALSE` = baja lógica. |
| `fecha_registro` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Fecha/hora de alta en BD. |
| `fecha_ultima_modificacion` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Actualizada por `trg_evidencias_modificacion` en UPDATE. |

### 3.3 `cap_archivos_evidencia`

Metadatos de archivos adjuntos privados e integridad SHA-256 (RF-04.04).

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_archivo` | `SERIAL` | `PRIMARY KEY` | Identificador del adjunto. |
| `id_evidencia` | `INT` | `NOT NULL`, FK → `evidencias(id_evidencia) ON DELETE RESTRICT` | Evidencia asociada. |
| `nombre_original` | `VARCHAR(255)` | `NOT NULL` | Nombre original sanitizado en aplicación. |
| `clave_almacenamiento` | `VARCHAR(300)` | `NOT NULL UNIQUE` | Clave relativa privada bajo `EVIDENCIAS_DIR` (`/data/evidencias` en plataforma central); no URL pública. |
| `tipo_mime` | `VARCHAR(100)` | `NOT NULL` | MIME que debe validar el backend; SQL solo exige no nulo. |
| `tamano_bytes` | `BIGINT` | `NOT NULL`, `CHECK (tamano_bytes > 0)` | Tamaño exacto en bytes. |
| `hash_sha256` | `CHAR(64)` | `NOT NULL`, `CHECK (hash_sha256 ~ '^[0-9a-f]{64}$')` | Huella SHA-256 hexadecimal minúscula; no es UNIQUE. |
| `id_usuario_carga` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Usuario que cargó el adjunto, no necesariamente autor del alta. |
| `fecha_carga` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Marca temporal de carga. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Bandera de estado del archivo. |

### 3.4 `cap_cadena_custodia`

Historial de eventos de una evidencia (RF-04.05), de solo inserción mediante `trg_custodia_solo_insercion`.

| Columna | Tipo SQL | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_movimiento` | `BIGSERIAL` | `PRIMARY KEY` | Identificador secuencial; orden ascendente de respuesta API. |
| `id_evidencia` | `INT` | `NOT NULL`, FK → `evidencias(id_evidencia) ON DELETE RESTRICT` | Evidencia afectada. |
| `accion` | `VARCHAR(30)` | `NOT NULL`, `CHECK` | `ALTA`, `MODIFICACION`, `BAJA_LOGICA`, `CARGA_ARCHIVO`, `DESCARGA_ARCHIVO`, `VERIFICACION_HASH`, `RELACION`, `BAJA_RELACION`, `ETIQUETA`, `QUITAR_ETIQUETA`. |
| `version` | `INT` | `NOT NULL` | Versión de evidencia correspondiente al movimiento. |
| `datos_anteriores` | `JSONB` | `NULL` | Estado/datos previos pertinentes. |
| `datos_nuevos` | `JSONB` | `NULL` | Estado/datos posteriores pertinentes. |
| `motivo` | `TEXT` | `NULL` | Justificación; obligatoria en modificaciones y bajas conforme al contrato de aplicación, aunque SQL admite NULL. |
| `id_usuario` | `INT` | `NOT NULL`, FK → `usuarios(id_usuario)` | Actor real de la operación. |
| `ip_origen` | `INET` | `NULL` | IP válida del cliente cuando se dispone de fuente confiable. |
| `fecha_movimiento` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Marca temporal del evento. |

### 3.5 Relaciones y etiquetas (RF-04.06)

#### 3.5.1 `cap_relaciones_evidencia`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| `id_relacion` | `SERIAL` | PK | Identificador de relación. |
| `id_evidencia_origen` | `INT` | `NOT NULL`, FK → evidencias | Extremo de origen. |
| `id_evidencia_destino` | `INT` | `NOT NULL`, FK → evidencias | Extremo de destino, distinto del origen. |
| `tipo_relacion` | `VARCHAR(50)` | `NOT NULL` | Tipo semántico de relación. |
| `descripcion` | `TEXT` | `NULL` | Descripción opcional. |
| `id_usuario` | `INT` | `NOT NULL`, FK → usuarios | Creador de la relación. |
| `fecha_registro` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Fecha de alta. |
| `activo` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Baja lógica de relación. |

`ck_rel_distintas` prohíbe autorrelaciones. `uk_rel_activa` es índice único parcial sobre LEAST(origen,destino), GREATEST(origen,destino), tipo_relacion WHERE activo. A→B y B→A del mismo tipo no pueden coexistir activas; se conserva la dirección original para visualización. Tipos distintos pueden coexistir; una baja permite un alta futura. La aplicación valida mismo expediente, extremos activos y permisos; conflictos concurrentes conocidos de unicidad devuelven 409. La baja de una relación con un extremo inactivo sigue como decisión pendiente; no ampliarla unilateralmente.

#### 3.5.2 `cap_etiquetas`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| `id_etiqueta` | `SERIAL` | PK | Identificador. |
| `nombre` | `VARCHAR(40)` | `NOT NULL UNIQUE` | Nombre del catálogo. |
| `color` | `VARCHAR(20)` | `NOT NULL DEFAULT 'cyan'` | Color de interfaz; opciones de aplicación. |

#### 3.5.3 `cap_evidencias_etiquetas`

| Columna | Tipo SQL | Restricciones | Descripción |
| --- | --- | --- | --- |
| `id_evidencia` | `INT` | `NOT NULL`, PK compuesta, FK → evidencias | Evidencia etiquetada. |
| `id_etiqueta` | `INT` | `NOT NULL`, PK compuesta, FK → cap_etiquetas | Etiqueta asignada. |
| `id_usuario` | `INT` | `NOT NULL`, FK → usuarios | Actor de la asignación. |
| `fecha_registro` | `TIMESTAMPTZ` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Fecha de asignación. |

La PK compuesta impide duplicados. Retirar etiqueta elimina solo la asociación y registra `QUITAR_ETIQUETA`; no elimina evidencia ni catálogo. La tabla puente no tiene `activo`. Normalización, paleta, política de visibilidad de nombres y colisiones globales se controlan en aplicación; estas últimas dos siguen por homologar. No revelar asociaciones o conteos ajenos. FK sin ON DELETE explícito conservan NO ACTION de PostgreSQL.

### 3.6 Trazabilidad de plantillas E5: diseño lógico y contrato interno en homologación

#### 3.6.1 Identidad y persistencia

| Dato lógico | Significado | Fuente confiable |
| --- | --- | --- |
| Tipo de entidad | `id_tipo_entidad`, clave E4 | Catálogo local aprobado |
| Origen de plantilla | Procedencia de la definición efectiva | Backend E4 |
| ID de plantilla | Identidad externa de la definición aplicada | Respuesta autenticada E5 |
| Versión de plantilla | Versión positiva de la definición efectiva | E5; verificada al guardar |
| Versión de evidencia | Revisión de la evidencia y sus cambios | `evidencias.version`, backend E4 |

La representación lógica candidata emplea `_plantilla` dentro de `evidencias.atributos`. El código de Arturo ya implementa esta representación; no es una columna nueva ni una restricción física aprobada. La identidad exacta del ID externo se homologará con el YAML de E5. No duplicar el registro analítico de E5 ni crear una FK entre módulos.

Ejemplo ficticio de valor persistido para una evidencia TELEFONO (ID externo ilustrativo):

```json
{
  "numero": "+524440001234",
  "_plantilla": {
    "origen": "EQUIPO_5",
    "id": "telefono",
    "version": 2
  }
}
```

| Origen | Persistencia prevista | Alta | Consulta / edición |
| --- | --- | --- | --- |
| `EQUIPO_5` | `_plantilla` con origen, ID real y versión efectiva positiva | Sí, referencia completa y vigente | Recuperar definición histórica exacta, compatible y autorizada. |
| `CATALOGO_LOCAL` | `{"origen":"CATALOGO_LOCAL"}` | Sí, explícita y sin ID/version externos | Definición local aplicable; respuesta de definición con ID/version nulos. |
| `SIN_REFERENCIA` | Ausencia de `_plantilla`; clasificación derivada en consulta, no nueva marca persistida | No; 422 | Definición local aplicable, conservando procedencia desconocida y datos históricos; bloqueo cuando no sea segura. |

La incorporación de `SIN_REFERENCIA` cuenta con conformidad funcional de Arturo y Moi en sus mensajes del 7 de diciembre y con implementación candidata observada. No implica aprobación de todos los caminos de código: aún debe protegerse la referencia dañada, el fallback local y la validación estricta. Los documentos de catálogo y requisitos v0.4 publicados antes de estos mensajes aún lo presentan como propuesta; esta revisión registra el avance posterior, sin modificar esos archivos.

Una clave `_plantilla` presente pero nula, mal formada, con origen no reconocido, o con identidad/version inválidas no equivale a ausencia. Debe conservarse el estado almacenado, informar inconsistencia y bloquear edición insegura; no reclasificar como local o SIN_REFERENCIA. La forma exacta de reportar referencias corruptas en consulta se homologará en OpenAPI, sin inventar un cuarto origen válido de alta. No ejecutar backfill ni reescribir custodia histórica.

#### 3.6.2 Proyección de definiciones y valor principal

Los siete JSON de E5 se proyectan sobre nueve claves E4 según catálogo v0.4; las tres restantes permanecen locales. El ID de JSON no garantiza el ID de la API. Validar tipo explícito, proyección, subtipo y campo principal semántico, no coincidencia literal de claves ni orden de campos.

| Definición E5 | Clave E4 | Campo principal / transformación |
| --- | --- | --- |
| persona | PERSONA | `nombre_completo` |
| cuenta | ALIAS | `nombre_usuario` → `usuario`; `plataforma:usuario` si se conoce plataforma; si no, solo usuario. |
| correo | CORREO | `direccion` → `correo` |
| telefono | TELEFONO | `numero`; `operador` → `compania` pendiente de homologación. |
| dominio_ip | DOMINIO / IP | `valor` → `dominio` / `direccion_ip`, según subtipo y formato compatibles. |
| cuenta | PERFIL_RED_SOCIAL | `url_perfil`; plataforma → `red_social`, usuario según proyección. |
| ubicacion | UBICACION | `nombre_lugar` → `descripcion` |
| organizacion | ORGANIZACION | `nombre` |
| Sin equivalente | VEHICULO / IMAGEN / DOCUMENTO | `placa` / `titulo` / `titulo`, respectivamente; catálogo local. |

La marca principal externa solo se acepta si corresponde al significado acordado para la clave E4. No elegir el primer obligatorio ni `operador` como principal de TELEFONO. Rechazar una proyección incompatible y no truncar `valor_principal` de más de 500 caracteres. Preservar los 44 campos de la semilla SQL.

Normalizar `tipo_dato` a `tipo`, `obligatorio` a `requerido`, `lista` a `seleccion`; `multiple=true` representa un arreglo validado por elemento. Mantener opciones canónicas y `opciones_detalle` valor/etiqueta, así como `solo_lectura`, `oculto`, `validacion`, `ayuda`, `fuente`, `seccion`, `orden` y `plantilla_destino` cuando corresponda. No tratar automáticamente tipos desconocidos como texto; `vinculo` y `evidencia` son referencias, no creación automática de relaciones o adjuntos. Su representación y validación requieren acuerdo. Aplicar solo validaciones externas compatibles y revisadas, no reglas arbitrarias.

Equivalencias acordadas: X (Twitter) → X; Móvil/Fijo/VoIP → MOVIL/FIJO/VOIP. Opciones no equivalentes (WhatsApp, GitHub, Reddit, Discord en red_social; Desconocido en tipo_linea), correo.valido, registros DNS y demás conversiones pendientes se resuelven según catálogo v0.4 sin inventar valores. Conservar escalares y opciones históricas intactas cuando no se editan.

#### 3.6.3 Campos institucionales y contexto

Acuerdo interno posterior a los documentos publicados: los tres campos `id_caso`, `numero_caso`, `id_capturista` no son atributos de negocio obligatorios; si el frontend los omite, no se rechaza por su ausencia. Si los envía con valor coincidente con el contexto confiable, el backend acepta y descarta; si difieren, devuelve 422. El candidato lo implementa en alta/edición, con comprobación unitaria de helpers, sin ejecución integrada acreditada.

| Campo | Alta: valor esperado | Edición: valor esperado | Persistencia nueva |
| --- | --- | --- | --- |
| `id_caso` | Ruta y caso autorizado | `evidencias.id_caso` | Columna propia, no JSONB duplicado. |
| `numero_caso` | Caso E3 consultado por backend | Caso E3 asociado a la evidencia | No duplicar en atributos. |
| `id_capturista` | Sesión autenticada | Autor original `evidencias.id_capturista`, no actor de edición | Columna propia, no JSONB duplicado. |

En edición se acepta también el valor institucional histórico intacto ya almacenado; se conserva como excepción histórica, sin escribir una nueva copia ni alterar su valor. Si el valor nuevo coincide con el contexto actual, descartarlo y conservar el histórico preexistente. No utilizar esos históricos como fuente de identidad o permiso. Preferir omisión en el payload de campos administrados por servidor; la tolerancia de valores coincidentes no autoriza al cliente a determinarlos. El actor de edición se registra en custodia/bitácora.

| Grupo adicional identificado en catálogo 4.3 | Tratamiento objetivo / estado |
| --- | --- |
| `titulo_caso`, `categoria_delito`, `prioridad_caso`, `estatus_caso` | Contexto E3 autorizado, no duplicar ni pedir como atributos dinámicos. Clasificación/implementación pendientes. |
| `fecha_captura` | Fecha de registro del sistema, distinta de `fecha_obtencion`; proyección por homologar. |
| `fuente`, `herramienta`, `fecha_obtencion`, `notas` | Columnas/metadatos E4; no sustituir ni duplicar por campos E5. |
| `nivel_confianza`, `fuentes`, `herramientas_usadas` y otros analíticos | Propios de captura E5; no imponerlos obligatoriamente en E4 sin acuerdo explícito. |
| `vinculo`, `evidencia_relacionada`, `fotografia` | Referencias; representación autorizada pendiente, sin crear archivo o vínculo automáticamente. |
| ID, versión y slug de E5 | Metadatos de definición, no campos de captura editables. |
| `rfc` y datos excluidos | No incorporar al formulario E4. |

No equiparar cualquier campo oculto/solo lectura con un campo institucional administrado. La lista completa, alias (`caso_id`, `folio_caso` en candidato UI), valores iniciales, snapshots si se autorizan y tratamiento de campos protegidos restantes requieren homologación Arturo–Moi/E5. El contexto confiable prevalece sobre un valor por defecto de plantilla para los campos institucionales. No pedir que el usuario proporcione valores que solo conoce el servidor. No permitir suplantación ni forzar una ampliación del alcance.

#### 3.6.4 Alta, consulta y edición histórica

E5 confirmó historial inmutable: cada cambio de definición crea una versión nueva. Las rutas externas declaradas son `GET /api/v1/plantillas` (filtros opcionales `tipo_entidad`, `activa`, respuesta `{total,data}`), `GET /api/v1/plantillas/{id}` y `GET /api/v1/plantillas/{id}/versiones/{version}` (404 si no existe). Usar JWT dirigido solo a servicio E5 configurado y confiable. El YAML definitivo y API real siguen pendientes de verificación. Estas rutas no pertenecen a E4.

**Alta:** `GET /tipos-entidad` ofrece definiciones proyectadas con `campos`, `origen_plantilla` y `referencia_plantilla` coherentes. POST admite `referencia_plantilla` externa completa o local explícita; el backend comprueba ID solicitado, versión, tipo/proyección, vigencia, principal y campos compatibles. No confiar en referencias cliente ni permitir que el modo antiguo sin referencia seleccione una definición externa que no pueda acreditarse. El tratamiento de compatibilidad `plantilla_id`/campos antiguos se homologará en v1.3.0; no ampliar rutas. Permitir catálogo local explícito ante ausencia, incompatibilidad o caída admisible; una definición E5 seleccionada no se sustituye silenciosamente. No encubrir 401/403 mediante fallback. Una histórica válida puede ser inactiva; una inactiva no se ofrece en alta.

**Consulta:** devolver `referencia_plantilla`, `definicion_plantilla` (origen, id, version, clave_tipo, campos), `edicion_habilitada`, `error_plantilla_historica`. Para local o SIN_REFERENCIA, entregar definición local comprobable con `id` y `version` nulos según contrato candidato; conservar el origen de referencia. Los IDs/versiones locales ficticios aún presentes en el candidato deben corregirse. La UI no puede usar una definición E5 vigente como respaldo de una evidencia local/histórica. Para E5, validar identidad y versión explícitas, tipo proyectado y campos válidos no vacíos. Si no se recupera la histórica compatible, conservar detalle autorizado y devolver definición null, edición deshabilitada y mensaje; no bloquear las demás operaciones autorizadas del expediente. 401/403 se propagan. `edicion_habilitada` respecto a plantilla no sustituye permisos, estado ni controles del backend.

**Edición:** resolver definición exacta nuevamente en backend; la ausencia de recuperación válida bloquea el PUT incluso de notas/procedencia. `atributos` puede omitirse cuando no cambian campos dinámicos. Si se envía el objeto de atributos, preservar históricos intactos y campos preexistentes huérfanos (no editables), rechazar nuevos desconocidos, cambios en ocultos/solo lectura y modificaciones de `_plantilla`. La eliminación explícita de opcionales editables se rige por contrato de formulario completo en homologación; no confundir omisión de un campo protegido o histórico con orden de borrado. Comparar valores JSON de forma sensible al tipo (`true` no equivale a `1`); no revalidar/normalizar innecesariamente históricos intactos. No cambiar tipo de evidencia ni referencia de plantilla por edición ordinaria, ni truncar o convertir retrospectivamente. Cualquier futura migración de definición requiere nuevo acuerdo, motivo, antes/después y versión de evidencia; no está habilitada por esta revisión.

| HTTP | Criterio de contrato objetivo |
| --- | --- |
| 422 | Referencia incompleta/inválida, SIN_REFERENCIA en alta, local con ID/version, proyección incompatible, datos institucionales no coincidentes o atributos no permitidos. |
| 409 | `detail.codigo = PLANTILLA_VERSION_CONFLICTO`; incluir mensaje y `version_vigente` cuando se conoce, recarga explícita. |
| 503 | `detail.codigo = PLANTILLA_NO_DISPONIBLE` si definición externa seleccionada no se recupera completa. |
| 409 | `detail.codigo = PLANTILLA_HISTORICA_NO_DISPONIBLE` si definición histórica exacta no puede recuperarse/validarse; no modificar datos. |
| 401 / 403 | Fallos de autenticación/autorización, sin fallback que encubra rechazo. |

No interpretar todos los 409 como conflicto de versión; caso cerrado, baja y otros conflictos mantienen sus reglas. La UI debe consumir `detail.codigo`, `detail.mensaje` y `version_vigente`; el cliente actual aún pierde el objeto detail y el formulario activa recarga ante cualquier 409. Verificación pendiente de corrección. Éxitos JSON conservan `{ok,data,mensaje}`, errores FastAPI `{detail:...}`; descarga binaria y `/health` central son excepciones.

#### 3.6.5 Protección y separación del JSONB

- `_plantilla` es metadato reservado de backend. El cliente presenta referencia por su campo de contrato, no escribe esa clave. El candidato elimina la clave del payload; el criterio de diseño es rechazar su manipulación explícita y preservar la referencia histórica. Homologar y probar, no afirmar que ya se cumple.
- Separar valores de negocio de metadatos técnicos en validación, búsqueda, renderizado, serialización y exportación autorizada. La búsqueda `q` no debe coincidir por ID/version técnicos; el GIN de atributos no separa permisos ni metadatos automáticamente.
- E9 consume solo contenido permitido; no exponer `_plantilla` interno ni claves de almacenamiento, ni datos institucionales históricos como fuente confiable. Una referencia de plantilla explícita solo se expone cuando el contrato y permiso la autorizan. El serializador candidato aún devuelve atributos crudos; falta separación. Revisar vistas y máscaras E7 con sus responsables, sin abrir acceso directo E4 ni modificar vistas ajenas unilateralmente.
- El alta registra referencia efectiva en custodia; preservar esa referencia durante cambios. No reescribir movimientos antiguos ni inventar acción adicional al CHECK. El JSONB actual permite esta representación; una estructura física alternativa exigiría nueva migración autorizada E1, no seleccionada aquí.

---

## 4. Operaciones de API previstas (prefijo y persistencia)

Conservar métodos/rutas del contrato vigente v1.2.0 mientras se prepara v1.3.0; los detalles de esquemas son objetivo documental. `/health` pertenece a E1 y no se duplica.

| Método | Ruta | Uso y efecto previsto |
| :---: | :--- | :--- |
| GET | `/api/v1/capturista/casos-asignados` | Casos activos en asignación compatible; administrador global, estatus/filtros, sin inventar asignaciones (RF-04.01). |
| GET | `/api/v1/capturista/tipos-entidad` | Doce tipos y definición proyectada con referencia (RF-04.02/08). |
| GET | `/api/v1/capturista/tipos-relacion` · `/etiquetas` | Catálogos auxiliares, política de nombres de etiquetas pendiente. |
| GET / POST | `/api/v1/capturista/casos/{id_caso}/evidencias` | Lista paginada/filtros autorizados; alta con procedencia y referencia verificadas (RF-04.02/03/07). E9 solo GET autorizado. |
| GET / PUT | `/api/v1/capturista/evidencias/{id_evidencia}` | Detalle, referencia/definición histórica; modificación con motivo, versión y custodia (RF-04.05). E9 solo GET autorizado. |
| PATCH | `/api/v1/capturista/evidencias/{id_evidencia}/baja` | Baja lógica con motivo (RF-04.05). |
| GET | `/api/v1/capturista/evidencias/{id_evidencia}/custodia` | Historial ascendente por id_movimiento; lectura sensible auditada (RF-04.05). |
| POST | `/api/v1/capturista/evidencias/{id_evidencia}/archivos` | Carga multipart `archivo`, SHA-256, custodia; versión vigente (RF-04.04). |
| GET | `/api/v1/capturista/archivos/{id_archivo}/verificacion` | Verificar hash, incluir INVESTIGADOR autorizado (RF-04.04). |
| GET | `/api/v1/capturista/archivos/{id_archivo}/descarga` | Descarga autenticada y verificada, `X-Hash-SHA256`, incluye INVESTIGADOR autorizado. |
| POST | `/api/v1/capturista/evidencias/{id_evidencia}/relaciones` | Relación del mismo caso y custodia ambos extremos (RF-04.06). |
| PATCH | `/api/v1/capturista/relaciones/{id_relacion}/baja` | Baja lógica de relación con motivo (RF-04.06). |
| GET | `/api/v1/capturista/casos/{id_caso}/grafo` | Nodos y aristas activos autorizados (RF-04.06). |
| POST / DELETE | `/api/v1/capturista/evidencias/{id_evidencia}/etiquetas[/{id_etiqueta}]` | Asignar/retirar asociación con custodia (RF-04.06). |
| GET | `/api/v1/capturista/casos/{id_caso}/resumen` | Resumen para E3, JWT ordinario autorizado; reutilización por E10 solo condicionada a seguridad delegada. |
| GET | `/api/v1/capturista/estadisticas` | Estadísticas propias solo ADMINISTRADOR; E8 consulta SQL directamente. |

Búsqueda: `q`, tipo, etiqueta independiente, id_capturista, desde/hasta (fecha_obtencion), con_archivo, incluir_bajas, page/limit (20 por defecto, máximo 100). Excluir bajas por defecto; `incluir_contenido=true` añade atributos de negocio/notas autorizados, sin binarios. Escapar comodines y evitar fugas por filtros/totales. Paginación `total`, `page`, `limit`, `items`. Política exacta de doble credencial con incluir_contenido y fechas por homologar. El DELETE de evidencia no es operación admitida (405 previsto).

---

## 5. Dependencias compartidas y adecuaciones de integración

| Propietario | Tabla o recurso | Uso de E4 / estado |
| --- | --- | --- |
| E1 | bitacora_auditoria | Eventos de alta, modificación, baja, lecturas sensibles y demás operaciones relevantes. |
| E1 | get_db, Base, EVIDENCIAS_DIR, main.py | Reutilizar infraestructura central y montaje de E4; no duplicar almacenamiento/ORM. |
| E2 | usuarios, roles | Identidad, usuario activo, rol general vigente y revocación; auth definitiva pendiente. |
| E2 | credenciales_servicio | Validación institucional de alcance, sin claves reales en tablas E4. |
| E3 | casos, asignaciones_caso | Estatus, contexto de expediente, asignación activa y rol contextual; resumen E4 consumido por E3. |
| E5 | API externa listado, detalle e histórico | JWT, vigencia, proyección, referencia efectiva; E5 referencia id_evidencia, sin duplicar binarios/custodia. YAML/API real pendientes. |
| E7 | Vistas y API consultor | Sin consumo directo E4 por acuerdo; comprobar máscaras y separación de JSONB. |
| E8 | evidencias, cap_tipos_entidad, cap_archivos_evidencia | SQL de registros activos, revisión estática PR #22 b9ebd471; sin nuevas vistas/credenciales E4. |
| E9 | Lista y detalle E4 | JWT usuario + API Key `evidencias:leer`; alcance limitado y permisos por caso. |
| E10 | Resumen E4 | Reutilización funcional acordada y simulada; JWT delegado + API Key `evidencias:resumen` condicionados a E1/E2/E10. Sin nuevas tablas/rutas. |

E6 y E11 no tienen interfaz directa E4 acordada. E4 registra herramienta como dato, no impone FK a catálogo E6 ni ejecuta herramientas.

### 5.1 Usuarios, asignaciones y autorización

E2 conserva usuarios.id_usuario SERIAL y otros campos obligatorios de su esquema; no crear usuarios provisionales solo con ID. Roles generales ADMINISTRADOR, CAPTURISTA y CONSULTOR; INVESTIGADOR contextual E3, SERVICIO no es rol general. E3 conserva `asignaciones_caso` con id_asignacion, id_caso, id_usuario, rol_en_caso, fecha_asignacion, id_usuario_asigno y activo; FK caso RESTRICT e índice único parcial según migración E3. No duplicar asignaciones.

| Identidad | Lectura | Escritura |
| --- | --- | --- |
| ADMINISTRADOR | Global sin asignación; estadísticas propias | Global solo ABIERTO / EN INVESTIGACION; actor real. |
| CAPTURISTA | Asignación activa compatible | Asignación CAPTURISTA activa y caso escribible. |
| CAPTURISTA con INVESTIGADOR contextual | Lectura/análisis del caso asignado, custodia, verificación SHA-256 y descarga autorizadas y auditadas | No por ese rol contextual. |
| CONSULTOR | Denegado en API E4 incluso con asignación INVESTIGADOR o delegación; consulta vía E7 | No. |
| E9 técnico | Lista/detalle con JWT de usuario y API Key evidencias:leer, sin elevar permisos | No. |
| E10 técnico (condicionado) | Solo resumen con identidad delegada institucional y alcance exclusivo evidencias:resumen | No. |

EN PAUSA y CERRADO son solo lectura incluso para administrador. La inserción de auditoría/custodia de lecturas autorizadas no habilita mutación de evidencia. Revalidar asignaciones activas, estatus, usuario activo y rol vigente antes de operar. Los datos cliente no determinan identidad ni permiso. La autenticación compartida `app.auth_jwt` de E1 es provisional en los cortes revisados; E2 debe completar revocación y rol vigente. Verificar firmas, nombres de dependencias y retornos en el código central final. Cabeceras de desarrollo solo en entorno aislado; no admin simulado ni claves de desarrollo en producción. No compartir secreto JWT ni almacenar tokens en auditoría.

### 5.2 Homologación ORM y montaje

| Tabla propia | Modelo SQLAlchemy a integrar |
| --- | --- |
| cap_tipos_entidad | TipoEntidad |
| evidencias | Evidencia |
| cap_archivos_evidencia | ArchivoEvidencia |
| cap_cadena_custodia | MovimientoCustodia |
| cap_relaciones_evidencia | RelacionEvidencia |
| cap_etiquetas | Etiqueta |
| cap_evidencias_etiquetas | EvidenciaEtiqueta |

Reutilizar Caso, AsignacionCaso, BitacoraAuditoria, Usuario (mapeo coordinado E1/E2), Base y get_db. El objetivo es un único mapeo de cada tabla y un único servicio de seguridad/custodia; la ubicación definitiva de modelos debe acordarse con E1, no crear duplicados ni usar create_all como sustituto de migraciones. Preservar tipos, FK, restricciones y defaults SQL.

Observaciones históricas de v0.3: ORM central Integer vs BIGSERIAL id_bitacora, VARCHAR(30) ORM vs VARCHAR(20) SQL rol_en_caso, ORM independiente E4 con algunas FK omitidas y String(64) vs CHAR(64) hash. Verificar su vigencia en el commit final; no modificar tablas ajenas ni declarar que continúan sin inspección nueva. Homologar copia grupal del SQL al blob aprobado.

**Bloqueo actual de consolidación (M01/M02/M04/M24):** en corte `4e61b4a`, `backend/app/main.py` monta `app.capturista.router` (paquete con routers, modelos y servicios propios). Los candidatos de Arturo y Héctor están en `backend/app/routers/`, `backend/app/services/`, `models_evidencias.py` y otros archivos fuera del paquete. No se acredita que los últimos cambios estén en el router ejecutado. Consolidar una sola implementación sobre `main.py` central, sin colisión con router E5 `capturista.py`; respetar montaje E4 API `/api/v1/capturista` y UI `/evidencias/*`, coexistencia E5 UI `/capturista`. No elegir unilateralmente un main.py ni montar las dos implementaciones E4 a la vez. Coordinar imports, servicios, modelos, fixtures y auth común; verificar listado de rutas/operationId y CORS `X-Hash-SHA256` en ambiente integrado. No fusionar candidatos antes de revisión y pruebas.

---

## 6. Cadena de custodia, auditoría e integridad

### 6.1 Diferencia entre los dos registros

| Aspecto | cap_cadena_custodia (E4) | bitacora_auditoria (E1) |
| --- | --- | --- |
| Finalidad | Historial de evidencia y operaciones | Trazabilidad institucional transversal |
| Identificador | id_movimiento BIGSERIAL | id_bitacora BIGSERIAL |
| Identidad | id_usuario obligatorio | id_usuario nullable para eventos sin identidad; E4 registra actor autenticado |
| Contexto | id_evidencia FK, version | modulo='CAPTURISTA', accion, entidad, id_entidad texto, id_caso (referencia lógica) |
| Datos | datos_anteriores, datos_nuevos, motivo | detalle JSONB, mínimo necesario |
| Tiempo / origen | fecha_movimiento, ip_origen INET | fecha_evento, ip_origen INET |
| Protección SQL | trg_custodia_solo_insercion | trg_bitacora_solo_insercion |

No inventar columnas `tipo_evento`, `tabla_afectada`, `id_registro` de diseños antiguos. Alias ORM no son columnas físicas. IP válida o NULL desde conexión/proxy confiable. No almacenar JWT, API Keys, secretos ni datos innecesarios en detalle. Diferenciar autor de evidencia, usuario de carga y actor de movimiento; no atribuir una edición al autor original si la realiza otra persona.

### 6.2 Operaciones y movimientos

| Operación | Acción SQL de custodia | Datos mínimos previstos | Versión registrada |
| --- | --- | --- | --- |
| Alta | ALTA | Estado inicial y referencia efectiva de plantilla cuando aplique; actor real | 1 |
| Edición | MODIFICACION | Datos pertinentes antes/después, motivo, preservación de referencia | Nueva versión |
| Baja lógica | BAJA_LOGICA | Cambio de activo, motivo | Nueva versión |
| Carga | CARGA_ARCHIVO | ID, tamaño, MIME y hash del archivo | Vigente |
| Descarga | DESCARGA_ARCHIVO | ID y resultado de verificación previa | Vigente |
| Verificación | VERIFICACION_HASH | Hash esperado/calculado cuando disponible y resultado | Vigente |
| Alta de relación | RELACION | ID, extremos y tipo; movimientos en ambas evidencias | Vigente de cada extremo |
| Baja de relación | BAJA_RELACION | ID, estado antes/después y motivo; ambos extremos | Vigente de cada extremo |
| Asignar etiqueta | ETIQUETA | Identificador/nombre y asociación | Vigente |
| Quitar etiqueta | QUITAR_ETIQUETA | Identificador/nombre de asociación retirada | Vigente |

Mantener las diez acciones del CHECK; una lectura de detalle/lista sensible/grafo/custodia se audita en bitácora según corresponda, no inventar un movimiento CONSULTA en custodia. INVESTIGADOR autorizado consulta custodia y verifica/descarga con movimientos existentes y auditoría pertinente. Registrar fallos de seguridad/integridad según operación y contrato, no éxitos falsos. Una descarga registrada acredita entrega iniciada por servidor, no recepción completa del cliente.

**Orden:** criterio interno v0.4, API de custodia ascendente por `id_movimiento`; la interfaz puede invertir para mostrar más reciente primero. El índice `idx_cust_evidencia_fecha` se conserva; no equivale al criterio de orden de respuesta. Un identificador de secuencia puede tener saltos y no demuestra por sí solo orden de commit global; no prometer continuidad numérica o inmutabilidad criptográfica.

### 6.3 Flujo transaccional y semántica de versiones

1. Autenticar actor real; obtener caso, asignación, estatus y permisos. Verificar alcance de credenciales delegadas cuando aplique.
2. Validar tipo/definición, datos, contexto institucional y operación; para mutación, controlar concurrencia y revalidar estado y autorización (bloqueo de fila o estrategia equivalente). No mantener una decisión de autorización obsoleta durante una mutación.
3. Aplicar cambio autorizado, conservar estado anterior/nuevo, referencia de plantilla y autor original; baja lógica sin eliminar evidencia.
4. Registrar custodia y auditoría necesarias en la misma sesión/transacción BD del cambio. Revertir si falla un registro requerido; no producir custodia de éxito ante rechazo.
5. Confirmar transacción. Para binarios, usar temporales/limpieza o compensación ante fallo de BD; disco y BD no son atómicos por sí solos.

**Criterio interno definido en v0.4:** `evidencias.version` inicia en 1; incrementar únicamente por modificación válida de datos o baja lógica. Adjuntos, relaciones, etiquetas y lecturas sensibles registran la versión vigente y no incrementan por sí solos. El trigger de modificación actualiza fecha_ultima_modificacion, no version. `cap_cadena_custodia.version` refleja la versión de la evidencia al movimiento; en relaciones con dos extremos puede diferir entre movimientos. La versión externa E5 no cambia por edición ordinaria y no es contador de evidencia. Motivo obligatorio para edición y bajas según contrato (mínimo 5 caracteres en criterios previos), SQL admite NULL. Edición sin cambios no incrementa versión (400 previsto). Rechazos 409/422/503 no modifican atributos, referencia, versión ni custodia de éxito. Las decisiones sobre atomicidad, concurrencia y servicio único requieren homologación y pruebas; el código previo incrementaba versión al adjuntar, por lo que debe verificarse el candidato consolidado.

Ejemplo ilustrativo de secuencia, no ejecución:

| id_movimiento | Acción | version | Estado |
| --- | --- | --- | --- |
| 101 | ALTA | 1 | Activa, referencia efectiva E5 v2 |
| 102 | CARGA_ARCHIVO | 1 | Activa; hash registrado |
| 103 | MODIFICACION | 2 | Activa; motivo y cambios; referencia E5 v2 intacta |
| 104 | ETIQUETA | 2 | Activa |
| 105 | BAJA_LOGICA | 3 | Inactiva; historial y binarios conservados |

### 6.4 Archivos y verificación SHA-256

Almacenamiento privado `EVIDENCIAS_DIR` (`/data/evidencias` central), clave interna única, nombre sanitizado y permisos restringidos (600 cuando corresponda). Límite de referencia 20 MB configurable (`MAX_ARCHIVO_MB`); lista permitida PDF, PNG, JPG, GIF, WEBP, TXT, CSV, JSON, DOCX, XLSX y compatibilidad de entidad. Verificar extensión y contenido/MIME, evitar path traversal. SQL solo exige tamaño positivo y forma hexadecimal de hash, no valida bytes, límite máximo ni MIME real. Backend calcula SHA-256 del archivo recibido, nunca confía en hash del cliente. Comprobar autorización por expediente antes de acceso al disco.

Verificación de discrepancia: 200 con `integro=false`; descarga alterada bloqueada 409; binario ausente 410; no entregar contenido en errores. Registrar resultado real de verificación/descarga y auditoría, exponer `X-Hash-SHA256` solo en descarga autorizada conforme a contrato; CORS ajustado por E1, falta prueba integrada E4. INVESTIGADOR autorizado verifica/descarga, no carga por ese rol. El hash acredita igualdad de bytes, no autenticidad de origen.

No borrar binarios de evidencias de baja. Excluir inactivos en acceso normal y estadísticas. IMAGEN/DOCUMENTO requieren adjunto activo válido para considerarse completos; `pendiente_archivo` se deriva, no nueva columna ni estado físico. Si falla una carga posterior al alta, conservar evidencia pendiente y reportar fallo real de archivo, sin afirmar éxito de carga. Verificar consistencia de disco/BD y compensación de temporales.

---

## 7. Restricciones e índices: garantías SQL y reglas de aplicación

| Regla | SQL aprobado | Aplicación / pruebas pendientes |
| --- | --- | --- |
| Integridad referencial | PK, FK y RESTRICT explícito según diccionario | Usuario/permiso/estatus y caso autorizado; no duplicar tablas. |
| Fecha de obtención | CHECK <= fecha_registro + INTERVAL '1 day' | Requisito no futura; el candidato de esquemas admite 5 min, discrepancia por homologar; zona horaria y límites por cerrar. |
| Atributos dinámicos | JSONB y catálogo local | Proyección E5, campos válidos, arreglos por elemento, principal semántico y límites; no truncamiento silencioso. |
| Referencia de plantilla | Sin columnas/FK/CHECK específicos | Identidad/versión efectiva, clasificación local/histórica, detección de corrupción, preservación y protección. |
| Campos institucionales | Columnas propias y FK; contexto E3 externo | Validar/descartar tres campos coincidentes; conservar históricos; clasificar restantes. |
| Versiones y motivos | DEFAULT 1; motivo nullable | Incremento solo edición/baja, versión vigente otros eventos, motivo y control concurrente. |
| Hash y archivo | CHECK tamaño positivo y formato SHA-256 | Cálculo real, MIME, límite, disco privado y verificación/descarga. |
| Relaciones | CHECK extremos distintos; UNIQUE parcial simétrico | Mismo caso, extremos activos, permisos, custodia y 409 concurrente. |
| Etiquetas | UNIQUE nombre; PK compuesta | Normalizar, color, autorización, colisión, privacidad de catálogo y custodia. |
| No borrado | DELETE evidencia bloqueado; UPDATE/DELETE custodia y bitácora protegidos por triggers propios | Restringir privilegios (incluido TRUNCATE), no borrar archivos físicos, preservar historial. |

### 7.1 Índices definidos

| Índice | Tabla / columnas | Finalidad |
| --- | --- | --- |
| idx_evid_caso_activo | evidencias (id_caso, fecha_registro DESC) WHERE activo | Listado activo por expediente. |
| idx_evid_tipo | evidencias (id_caso, id_tipo_entidad) | Filtro por tipo/caso. |
| idx_evid_atributos | evidencias GIN (atributos) | Consultas JSONB compatibles con índice. |
| idx_evid_busqueda_fulltext | evidencias GIN to_tsvector('spanish', valor_principal, fuente, herramienta y notas concatenados) | Búsqueda textual; no incluye atributos JSONB. |
| idx_arch_evidencia | cap_archivos_evidencia (id_evidencia) | Adjuntos por evidencia. |
| idx_arch_hash | cap_archivos_evidencia (hash_sha256) | Búsqueda por huella; no impide hashes iguales. |
| idx_cust_evidencia_fecha | cap_cadena_custodia (id_evidencia, fecha_movimiento DESC) | Historial por fecha; no sustituye ORDER BY id_movimiento para API. |
| uk_rel_activa | cap_relaciones_evidencia (LEAST, GREATEST, tipo_relacion) WHERE activo | Unicidad activa en ambos sentidos. |

No añadir índices sin necesidad comprobada; `q` con comodines puede no usar fulltext. Revisar planes de ejecución con consultas reales. GIN no valida esquema JSONB ni separa campos reservados o permisos.

### 7.2 Consumo de datos por otros módulos

**E3:** resumen `id_caso`, `total_evidencias`, `total_archivos`, `total_relaciones`, `ultima_captura`, `capturistas`, `por_tipo_entidad`. Caso vacío: ceros, listas vacías y última captura null. Evidencias activas; archivos activos de evidencias activas; relaciones activas con ambos extremos activos. Evitar multiplicación de filas por joins. Lecturas sensibles INVESTIGADOR autorizado y auditoría correspondientes. E3 conserva su API de casos.

**E8:** SQL directo sobre evidencias (id_evidencia, id_caso, id_capturista, id_tipo_entidad, herramienta, fecha_registro), cap_tipos_entidad (clave, nombre), cap_archivos_evidencia (id_archivo, id_evidencia, tipo_mime, hash_sha256, fecha_carga). Filtrar ambas tablas activas; PR #22 revisado estáticamente b9ebd471, JOIN tipos/LEFT JOIN archivos activos y COUNT(DISTINCT). `archivos_sha256` cuenta registros con hash, no verificaciones físicas. No generar vistas o credenciales E4 adicionales. E8 atribuye archivos por autor de evidencia en revisión anterior; E4 propia por usuario de carga, no equiparar sin acuerdo. Validar PI-07/PI-12. Estadísticas E4 solo ADMINISTRADOR; actividad por fecha_registro/fecha_carga, búsqueda por fecha_obtencion; zona horaria e inclusividad pendientes.

**E9:** GET lista paginada y detalle exclusivamente con JWT usuario y API Key `evidencias:leer`. `incluir_contenido=true` añade atributos de negocio/notas autorizados; no binarios, clave_almacenamiento, custodia, grafo, resumen, estadísticas, catálogos ni escritura. La clave no sustituye usuario ni amplía asignaciones, no hacer fallback ante clave inválida. Identificación confiable de petición delegada sin clave y política exacta de incluir_contenido pendientes E1/E2/E9; no habilitar acceso sin estos controles. E9 responsable de indexación y no reutilización no autorizada; sin volcados masivos. Separar metadatos internos antes de serializar.

**E10:** reutilizar el mismo resumen E3, sin nueva tabla ni ruta y sin acceso a lista/detalle, binarios, atributos, etiquetas, custodia u otras operaciones. E10 reportó compatibilidad de comando /resumen en simulación y E2 confirmó viabilidad de alcance `evidencias:resumen` exclusivo e independiente de `evidencias:leer`. Requiere JWT delegado institucional del usuario, vínculo vigente, identidad/rol vigentes, revocación y permiso de caso, además de API Key. No aceptar ID de usuario arbitrario, compartir secreto ni ampliar acceso; la emisión/intercambio, identificación y restricción del token requieren acuerdo E1/E2/E10. JWT humano autorizado conserva resumen ordinario; la delegación no puede omitir clave ni reutilizar token en otras rutas. Mantener deshabilitado hasta verificación; no confundir simulación con integración real ni con posposición definitiva.

**E5:** aplicar proyecciones, contexto y persistencia descritos en 3.6 y catálogo v0.4, incluida histórica exacta. E5 conserva definición/versión y captura analítica; referencia id_evidencia. No duplicar original ni custodias; no cambiar semilla SQL. YAML, tipos, equivalencias y referencias reales pendientes.

**E7:** vistas propias y API `/api/v1/consultor/*` con permisos, vigencia, máscaras y auditoría; no acceso directo E4. Revisar exclusión de `_plantilla` y valores internos/históricos no autorizados en vistas/máscaras, sin modificar unilateralmente archivos de E7. No acreditar consulta segura solo por filtros de aplicación E4 cuando E7 lee SQL.

---

## 8. Verificación prevista y pendientes

Se conservan MD-01–MD-12 y se amplían cuatro criterios de diseño para nuevas condiciones de integración. Los IDs MD-13–MD-16 son nuevos criterios del modelo (no IDs de casos del plan ni RF adicionales). Todos son objetivos de aceptación pendientes de verificación en el candidato consolidado.

| ID | Criterio de aceptación | Trazabilidad principal |
| --- | --- | --- |
| MD-01 | Aplicar migraciones centrales en BD aislada; comprobar siete tablas, doce claves, 44 campos locales, FK y SQL aprobado. | CAT-01; M02, M28, M29 |
| MD-02 | Rechazar DELETE de evidencia, UPDATE/DELETE de custodia/bitácora; comprobar privilegios y límites de triggers. | RF-04.05; M04, M28 |
| MD-03 | Rechazar autorrelación, duplicado directo/inverso incluso concurrente y relación entre casos; validar extremos, estado y permisos. | RF-04.06; M20; PI-08 |
| MD-04 | Edición/baja con motivo, actor real, incremento de versión y movimiento; otros eventos versión vigente; API custodia ordenada por id_movimiento; rollback ante fallo. | HU-04; M04, M20; PI-10 |
| MD-05 | Cargar archivo válido, hash real, detectar alteración/ausencia, impedir descarga y verificar limpieza/compensación de fallos; adjunto no incrementa versión. | HU-03; CAT-07; M03, M04, M14 |
| MD-06 | Validar rol, asignación/estatus y ADMINISTRADOR sin escritura en pausa/cerrado; INVESTIGADOR contextual autorizado consulta custodia, verifica/descarga con trazabilidad, no escribe; CONSULTOR directo denegado. | HU-01/03/04/07; M05, M07, M17 |
| MD-07 | Resumen E3 y conteos E8 con bajas, relaciones, múltiples archivos y fechas sin sobreconteo; distinguir autor y usuario de carga. | HU-08; M15, M16; PI-07/PI-12 |
| MD-08 | E9 lista/detalle doble credencial, permisos y contenido autorizado; rechazar alcance indebido, clave sola/inválida y demás operaciones. Sin rutas privadas. | HU-09; CAT-08; M06, M18 |
| MD-09 | Proyección de siete a nueve, principal semántico, ALIAS conocido/desconocido, opciones, múltiples y equivalencias; preservar datos anteriores sin alterar SQL. | CAT-02/03/04/10; M08, M10–M12 |
| MD-10 | Alta conserva ID/version E5 efectivos y custodia, independiente de versión evidencia; alta local sin identidad ficticia; SIN_REFERENCIA solo consulta histórica, no alta ni backfill. | CAT-11/13/18; M09, M10 |
| MD-11 | Rechazar manipulación de `_plantilla`, versión de alta desactualizada e histórica incompatible; preservar referencia, campos protegidos y datos históricos; rollback sin éxito falso. | CAT-11/12/14/18; M09, M11, M13 |
| MD-12 | Separar metadatos de negocio en búsqueda, serialización, E9 y vistas/máscaras E7; preservar históricos y no exponer internos. | RF-04.07; M09, M17, M18 |
| MD-13 | Alta/PUT: tres institucionales ausentes o coincidentes no bloquean ni se duplican; diferentes 422 sin cambio/custodia de éxito. Edición usa autor original y conserva institucional histórico intacto. Clasificar restantes y evitar suplantación. | CAT-10/15/18; HU-10 CA-14; M11–M13 |
| MD-14 | Metadatos dañados no equivalen a SIN_REFERENCIA; bloquear edición insegura. Comprobar local explícita, histórica exacta, definición no vacía, vigencia de alta, y no inferir ID/version; UI no usa E5 como fallback local. | CAT-12–CAT-17; M09–M13 |
| MD-15 | E10 condicionado: alcance independiente, JWT delegado/vínculo/revocación/permisos, denegar sin clave o en otra ruta; resumen JWT ordinario no se altera. No ejecutar variante positiva como aceptación hasta cerrar dependencia. | HU-08 CA-03/04/05; M05, M19 |
| MD-16 | Consolidar un solo router/ORM/auth/custodia; verificar código montado, rutas/operationId y CORS, errores 409/503/422 discriminados por UI y pruebas API/PostgreSQL/frontend del mismo corte. | CAT-17/18; M01–M04, M13, M21–M24, M29 |

Los criterios MD se vinculan con los IDs existentes del plan v0.3: PU-50–PU-54, PI-14/16/17 y PA-13/17/18 para plantillas/históricos, PI-07/12 para conteos, PI-08/10 para concurrencia/atomicidad, PU-31/32/33 y PU-40/PA-15 para T24 según notas. Ampliar variantes en el plan v0.4; no asignar aquí nuevos IDs de pruebas ni contabilizar pruebas no aplicables como aprobadas.

### 8.1 Estado de revisión y hallazgos al corte del 7 de diciembre

| Área | Evidencia / estado |
| --- | --- |
| SQL | Blob `318cf28a80048df378b0e9ff5fb8cb77e1634403`, contrastado estáticamente; diagrama y siete tablas conservados. |
| Arturo | Candidato consolidado `4e61b4a` (incluye `cbc6709`, `a4d17c9`, `4f1a25f`, `77c0761`): tres institucionales, validación histórica, principal y prueba adicional. Favorable con observaciones; no montaje ni ejecución acreditados en este corte. |
| Moi | `9ef0cf3`, `4d46f14`, `5567ca2`: formulario, panel y detalle; SIN_REFERENCIA, preservación y contexto. Favorable con observaciones; build y pruebas conjuntas pendientes. |
| Pruebas Arturo | 6 funciones de evidencias y 23 de plantillas, dos parametrizaciones binarias: 31 casos previstos por conteo estático. Arturo reporta que las previas pasan; no se dispone de nueva salida reproducida por esta revisión. 14 aprobadas reportadas en un corte anterior no acreditan estos 31. |
| T24 | 20 casos previstos en contribución Héctor; fixtures comunes pendientes. Héctor toma conftest.py coordinado con Juan; no se duplicará infraestructura. |
| Juan | Evidencia histórica `79de2da` sobre central `cad15b9`: 100 passed Capturista SQLite, 136 passed/12 skipped/10 warnings suite y 38/38 comprobaciones PostgreSQL 16.15, según registros publicados. No corresponden al corte actual. |
| E1 | Parches de semilla, CORS y test ranking publicados; 38 pruebas reportadas por E1 tras corrección independiente E6/E8. Reproducir sin atribuir fallos ajenos al E4. |

Hallazgos de la auditoría Arturo–Moi, pendientes de corrección y prueba (IDs A01–A07/MO01–MO05 de seguimiento local de esa auditoría, no sustituyen acuerdos A01/A02/A03/A05/A07/A08/A09/A10 de minuta ni matriz M01–M29):

| ID auditoría | Hallazgo | Sección / matriz |
| --- | --- | --- |
| A01 | Clasificar institucionales adicionales y analíticos, aliases/contexto; tres campos ya tratados. | 3.6.3; M11/M12 |
| A02 | Tipos desconocidos pasan a texto; completar lista/múltiples, vínculos, referencias y validaciones. | 3.6.2; M10/M11 |
| A03 | Principal E5 explícito puede prevalecer indebidamente sobre principal semántico E4 (prueba operador/TELEFONO). | 3.6.2; M08/M10/M12 |
| A04 | Comparación literal de tipo y falta de proyección completa cuenta/dominio_ip y nombres de campos. | 3.6.2; M10/M12 |
| A05 | plantilla_e5_completa solo acredita presencia de ID/tipo/version; falta vigencia, identidad solicitada, compatibilidad y camino antiguo. | 3.6.4; M10 |
| A06 | Metadatos dañados/identidad desconocida pueden confundirse con local/SIN_REFERENCIA; definición local aún genera ID/version internos. | 3.6.1/3.6.4; M09 |
| A07 | Protección de ocultos, comparación estricta JSON, rechazo de _plantilla y preservación de contexto histórico. | 3.6.3–3.6.5; M11 |
| MO01 | cliente.js pierde detail objeto; formulario trata cualquier 409 como conflicto de plantilla. | 3.6.4; M13 |
| MO02 | Alta externa puede construir referencia incompleta o inferida. | 3.6.4; M13 |
| MO03 | Coincidencia histórica UI no exige siempre identidad explícita, tipo, origen y campos no vacíos. | 3.6.4; M13 |
| MO04 | Fallback tipoVigente puede ser E5 en evidencia local/sin referencia. | 3.6.4; M09/M13 |
| MO05 | Envío general de ocultos/solo lectura, aliases y prioridad de valores iniciales por homologar. | 3.6.3; M12/M13 |

### 8.2 Condiciones de cierre

- Seguridad definitiva E1/E2, identificación delegada E9 y acuerdo E10; no habilitar E10 por simulación.
- E5 YAML/API real, proyecciones/validaciones, tratamiento completo de contexto institucional, históricos y errores, protección/separación JSONB, revisión de E7.
- Homologar modelos, rutas, montaje, custodia, permisos y fixtures; no conectar ambos candidatos paralelos ni ejecutar pruebas destructivas sobre datos a conservar. Coordinar copia SQL grupal aprobada.
- Mantener pendientes de relaciones/etiquetas (visibilidad, colisión, extremo inactivo), fechas/estadísticas y compensación de archivos. No reabrir criterios ya definidos de versión/orden; falta implementación y prueba.
- Ejecutar pruebas sobre PostgreSQL/Docker aislado con JWT y UI correspondientes; documentar commit, comando, entorno, entradas ficticias y resultado, además de build/QA. No publicar PR definitivo ni manuales finales por una revisión favorable estática.
- Actualizar OpenAPI v1.3.0 y plan de pruebas v0.4 independientemente; revisar luego referencias/estados de catálogo, requerimientos y matriz para reflejar los acuerdos Arturo–Moi sin confundir confirmación funcional con cierre de implementación.

**Nota de consistencia documental:** M09 de matriz v0.4 ubica por error `_plantilla` en `cap_tipos_entidad.atributos`; la ubicación lógica coherente con minuta, alcance, catálogo, requisitos y candidato es `evidencias.atributos`. Se registra la errata; no se modifica matriz ni SQL. El tratamiento de metadatos corruptos en respuesta y lista completa de campos institucionales quedan por acordar; este documento no fija un nuevo discriminador ni una nueva política de datos por cuenta propia.

---

## 9. Control de versión y referencias

- v0.1: diseño original del modelo y rutas.
- v0.2: diccionario ampliado, índice simétrico corregido, dependencias y custodia/auditoría homologadas, criterios de aceptación y límites de SQL.
- v0.3 (06/12/2026): conserva diagrama físico, siete tablas, índices, diez acciones y MD-01–MD-09; acuerdos E3/E5/E7, revisión estática E8, propuesta de metadatos y MD-10–MD-12.
- v0.4 (07/12/2026): conserva diagrama, esquema, ocho índices, diez acciones y MD-01–MD-12; actualiza diseño de plantillas, SIN_REFERENCIA con conformidad funcional posterior, validación de tres institucionales, históricos, custodia/versionamiento/orden, seguridad E9/E10 condicionada y consolidación. Añade MD-13–MD-16 como criterios previstos, sin nuevos RF, tablas, columnas ni rutas. Incluye hallazgos de la auditoría del corte 4e61b4a. No implica aprobación de integración ni cambios físicos.

Referencias principales (rutas relativas a este archivo en repo exclusivo E4):

- [Migración aprobada](../../database/migrations/V202611250401__eq04_capturista_evidencias.sql) — blob `318cf28a80048df378b0e9ff5fb8cb77e1634403`.
- [Modelo anterior v0.3](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/docs/03_diseno/modelo_de_datos_de_evidencia_y_cadena_de_custodia.md) — blob `a0e8f0bf199baa08b480918313616ef6333e0da5`.
- [Catálogo v0.4](../02_requerimientos/catalogo_de_tipos_de_entidades.md) — blob `e4ce8f90e674eca3b23ad9ffd6058d04c9ade336`, secciones 4–6.
- [Requerimientos e historias v0.4](../02_requerimientos/requerimientos_detallados_e_historias_de_usuario.md) — commit `04dec75`, blob `6ca52cad2765c21621c6a17f2bb93c286e3149ac`.
- [Alcance v0.3](../01_alcance/Alcance_Modulo4_UDINT_v0.3.docx), [Minuta v0.4](../07_gestion/Minuta_acuerdos_integracion_Equipo4_v0.4.docx), [Matriz v0.4](../07_gestion/Matriz_adecuaciones_Equipo4_v0.4.xlsx): acuerdos y criterios internos registrados en actualización documental previa; leer versiones vigentes para cambios posteriores.
- [OpenAPI vigente v1.2.0](../04_integracion/openapi_eq04.json), [Notas de contrato](../04_integracion/NOTAS_CONTRATO_EQ04.md), [Notas T24](../04_integracion/NOTAS_TAREA24_RF0406.md), [Plan de pruebas vigente v0.3](../05_pruebas/plan_de_pruebas.md). Versiones objetivo todavía no publicadas por esta revisión.
- [Corte candidato Arturo–Moi](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/tree/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e), [adaptador](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/backend/app/services/plantillas.py), [router evidencias](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/backend/app/routers/evidencias.py), [serialización](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/backend/app/services/serializacion.py), [pruebas plantillas](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/backend/test/test_plantillas_e5.py).
- [Formulario Moi](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/frontend/src/modules/capturista/components/FormularioEvidencia.jsx), [cliente API](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/frontend/src/modules/capturista/api/cliente.js), [main.py del corte](https://github.com/gatalicto/UDINT-Equipo04-Modulo-Capturista/blob/4e61b4adbd2459d6faaa2fb40bd9957e0ae74f1e/backend/app/main.py).
- Mensajes de Arturo y Moi del 07/12/2026 y auditoría estática conjunta registrada en conversación de coordinación; conformidad funcional y pendientes, no evidencia de ejecución.
- [Evidencia de pruebas de Juan](../../evidencias_pruebas/COMANDOS_Y_ENTORNO.md) y [incidencia E6/E8](../../evidencias_pruebas/Incidencia_test_ranking_herramientas_E6.md), resultados de cortes anteriores.
- [Central UDINT, revisión f632e45](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/f632e451ef0ab33aa4a450dd223d9cdbacadc2ee) y [corte b9e0dc7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9), antecedentes documentados.
- [OpenAPI E7](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/blob/main/docs/eq07_openapi_consultor.yaml); [PR #22 E8](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/22), revisión estática; [PR #14 E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/pull/14), anterior a nuevas rutas comunicadas. [Siete JSON E5](https://github.com/Manuel181850/Modulo-1-Ingenieria-de-software/tree/b9e0dc7e646fb96892e4e89991648b13ae2fdab9/frontend/src/modules/capturas/data/Plantillas_OSINT_Equipo5/json), YAML definitivo pendiente.

**Límite de esta revisión:** actualización documental basada en lectura de SQL, modelo v0.3, catálogo y requerimientos v0.4, acuerdos de minuta/matriz previamente recuperados y auditoría de candidatos. No ejecuta migraciones, pytest, concurrencia, compilación UI ni API real E5. No modifica código, SQL, ramas, otros documentos publicados ni repositorios.
