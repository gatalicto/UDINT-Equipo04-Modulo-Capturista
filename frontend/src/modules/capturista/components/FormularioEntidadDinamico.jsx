import { useEffect, useState } from 'react';
import { registrarEvidencia, modificarEvidencia } from '../services/capturistaApi';

function toLocalDateTimeInput(isoString) {
  const date = isoString ? new Date(isoString) : new Date();
  if (Number.isNaN(date.getTime())) return '';
  const pad = (n) => String(n).padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function buildInitialAtributos(tipoObj, existingAtributos = {}) {
  if (!tipoObj?.campos) return { ...existingAtributos };
  const result = {};
  for (const campo of tipoObj.campos) {
    const val = existingAtributos?.[campo.nombre];
    if (campo.multiple) {
      result[campo.nombre] = Array.isArray(val) && val.length > 0 ? [...val] : [''];
    } else if (campo.tipo === 'booleano') {
      result[campo.nombre] = Boolean(val);
    } else {
      result[campo.nombre] = val ?? '';
    }
  }
  return result;
}

function InputCampoSimple({ campo, value, onChange }) {
  const baseClass =
    'w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100 focus:outline-none focus:border-cyan-500';

  if (campo.tipo === 'texto_largo') {
    return (
      <textarea
        rows={2}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !campo.multiple}
        className={baseClass}
      />
    );
  }

  if (campo.tipo === 'seleccion') {
    return (
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={campo.requerido && !campo.multiple}
        className={baseClass}
      >
        <option value="">Selecciona una opción...</option>
        {(campo.opciones || []).map((opt) => (
          <option key={opt} value={opt}>
            {opt}
          </option>
        ))}
      </select>
    );
  }

  if (campo.tipo === 'booleano') {
    return (
      <label className="inline-flex items-center gap-2 text-sm text-slate-300 cursor-pointer">
        <input
          type="checkbox"
          checked={Boolean(value)}
          onChange={(e) => onChange(e.target.checked)}
          className="rounded border-slate-600 bg-slate-950 text-cyan-500"
        />
        <span>Sí / Confirmado</span>
      </label>
    );
  }

  const typeMap = {
    correo: 'email',
    url: 'url',
    numero: 'number',
    fecha: 'date',
    telefono: 'tel',
  };

  return (
    <input
      type={typeMap[campo.tipo] || 'text'}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      required={campo.requerido && !campo.multiple}
      placeholder={campo.etiqueta || campo.nombre}
      className={baseClass}
    />
  );
}

export default function FormularioEntidadDinamico({
  idCaso,
  tiposEntidad = [],
  evidenciaEditar = null,
  onGuardado,
  onCancelar,
}) {
  const esEdicion = Boolean(evidenciaEditar);

  const [claveTipo, setClaveTipo] = useState(
    evidenciaEditar?.tipo?.clave || tiposEntidad[0]?.clave || 'CORREO'
  );
  const tipoSeleccionado =
    tiposEntidad.find((t) => t.clave === claveTipo) || tiposEntidad[0] || null;

  const [atributos, setAtributos] = useState(() =>
    buildInitialAtributos(tipoSeleccionado, evidenciaEditar?.atributos)
  );
  const [fuente, setFuente] = useState(evidenciaEditar?.fuente || '');
  const [herramienta, setHerramienta] = useState(evidenciaEditar?.herramienta || '');
  const [fechaObtencion, setFechaObtencion] = useState(() =>
    toLocalDateTimeInput(evidenciaEditar?.fecha_obtencion)
  );
  const [notas, setNotas] = useState(evidenciaEditar?.notas || '');
  const [motivo, setMotivo] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!esEdicion && tipoSeleccionado) {
      setAtributos(buildInitialAtributos(tipoSeleccionado));
    }
  }, [claveTipo, esEdicion, tipoSeleccionado]);

  const handleCampoChange = (nombre, valor) => {
    setAtributos((prev) => ({ ...prev, [nombre]: valor }));
  };

  const handleMultipleChange = (nombre, index, valor) => {
    setAtributos((prev) => {
      const arr = Array.isArray(prev[nombre]) ? [...prev[nombre]] : [''];
      arr[index] = valor;
      return { ...prev, [nombre]: arr };
    });
  };

  const agregarItemMultiple = (nombre) => {
    setAtributos((prev) => ({
      ...prev,
      [nombre]: [...(Array.isArray(prev[nombre]) ? prev[nombre] : []), ''],
    }));
  };

  const quitarItemMultiple = (nombre, index) => {
    setAtributos((prev) => {
      const arr = (prev[nombre] || []).filter((_, i) => i !== index);
      return { ...prev, [nombre]: arr.length > 0 ? arr : [''] };
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const fechaIso = new Date(fechaObtencion);
    if (Number.isNaN(fechaIso.getTime())) {
      setError('La fecha de obtención no es válida.');
      return;
    }
    if (fechaIso.getTime() > Date.now() + 60_000) {
      setError('La fecha de obtención no puede ser futura.');
      return;
    }

    const atributosLimpios = {};
    for (const campo of tipoSeleccionado?.campos || []) {
      const raw = atributos[campo.nombre];
      if (campo.multiple) {
        const lista = (Array.isArray(raw) ? raw : [])
          .map((v) => (typeof v === 'string' ? v.trim() : v))
          .filter((v) => v !== '' && v !== null && v !== undefined);
        if (campo.requerido && lista.length === 0) {
          setError(`El campo "${campo.etiqueta || campo.nombre}" requiere al menos un valor.`);
          return;
        }
        if (lista.length > 0) {
          atributosLimpios[campo.nombre] =
            campo.tipo === 'numero' ? lista.map(Number) : lista;
        }
      } else if (campo.tipo === 'booleano') {
        atributosLimpios[campo.nombre] = Boolean(raw);
      } else if (raw !== '' && raw !== null && raw !== undefined) {
        atributosLimpios[campo.nombre] =
          campo.tipo === 'numero' ? Number(raw) : String(raw).trim();
      }
    }

    setEnviando(true);
    try {
      let resultado;
      if (esEdicion) {
        resultado = await modificarEvidencia(evidenciaEditar.id_evidencia, {
          atributos: atributosLimpios,
          fuente: fuente.trim(),
          herramienta: herramienta.trim(),
          fecha_obtencion: fechaIso.toISOString(),
          notas: notas.trim() ? notas.trim() : null,
          motivo: motivo.trim(),
        });
      } else {
        resultado = await registrarEvidencia(idCaso, {
          clave_tipo: tipoSeleccionado.clave,
          atributos: atributosLimpios,
          fuente: fuente.trim(),
          herramienta: herramienta.trim(),
          fecha_obtencion: fechaIso.toISOString(),
          notas: notas.trim() ? notas.trim() : null,
        });
      }
      onGuardado?.(resultado);
    } catch (err) {
      setError(err.message || 'No se pudo guardar la evidencia.');
    } finally {
      setEnviando(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-slate-900 border border-slate-800 rounded-lg p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3">
        <div>
          <h3 className="text-base font-semibold text-cyan-400">
            {esEdicion
              ? `Modificar Evidencia #${evidenciaEditar.id_evidencia} (v${evidenciaEditar.version})`
              : 'Registrar Nueva Evidencia OSINT'}
          </h3>
          {tipoSeleccionado && (
            <p className="text-xs text-slate-400 mt-0.5">
              Origen plantilla: <span className="font-mono text-slate-300">{tipoSeleccionado.origen_plantilla}</span>
              {tipoSeleccionado.requiere_archivo && (
                <span className="ml-2 text-amber-400">
                  • Requiere adjuntar archivo tras guardar
                </span>
              )}
            </p>
          )}
        </div>
        <button
          type="button"
          onClick={onCancelar}
          className="text-xs text-slate-400 hover:text-slate-200 px-2.5 py-1 rounded border border-slate-700"
        >
          Cancelar
        </button>
      </div>

      {error && (
        <div className="p-3 rounded bg-rose-950/60 border border-rose-800 text-rose-200 text-xs">
          {error}
        </div>
      )}

      {/* Selector de tipo de entidad */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1">
            Tipo de Entidad *
          </label>
          <select
            value={claveTipo}
            disabled={esEdicion}
            onChange={(e) => setClaveTipo(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100 disabled:opacity-60"
          >
            {tiposEntidad.map((t) => (
              <option key={t.clave} value={t.clave}>
                {t.nombre} ({t.clave})
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1">
            Fecha y hora de obtención *
          </label>
          <input
            type="datetime-local"
            required
            value={fechaObtencion}
            onChange={(e) => setFechaObtencion(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100"
          />
        </div>
      </div>

      {/* Campos dinámicos del catálogo / Equipo 5 */}
      {tipoSeleccionado?.campos?.length > 0 && (
        <div className="bg-slate-950/60 border border-slate-800 rounded-md p-4 space-y-3">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Atributos de {tipoSeleccionado.nombre}
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {tipoSeleccionado.campos.map((campo) => (
              <div
                key={campo.nombre}
                className={campo.tipo === 'texto_largo' || campo.multiple ? 'md:col-span-2' : ''}
              >
                <label className="block text-xs font-medium text-slate-300 mb-1">
                  {campo.etiqueta || campo.nombre}
                  {campo.requerido && <span className="text-rose-400 ml-1">*</span>}
                  {campo.principal && (
                    <span className="ml-2 text-[10px] px-1.5 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
                      Principal
                    </span>
                  )}
                </label>

                {campo.multiple ? (
                  <div className="space-y-2">
                    {(Array.isArray(atributos[campo.nombre])
                      ? atributos[campo.nombre]
                      : ['']
                    ).map((val, idx) => (
                      <div key={idx} className="flex items-center gap-2">
                        <InputCampoSimple
                          campo={campo}
                          value={val}
                          onChange={(nuevo) => handleMultipleChange(campo.nombre, idx, nuevo)}
                        />
                        <button
                          type="button"
                          onClick={() => quitarItemMultiple(campo.nombre, idx)}
                          className="px-2.5 py-1.5 text-xs bg-slate-800 hover:bg-rose-900/60 text-slate-300 rounded border border-slate-700"
                          title="Quitar elemento"
                        >
                          Quitar
                        </button>
                      </div>
                    ))}
                    <button
                      type="button"
                      onClick={() => agregarItemMultiple(campo.nombre)}
                      className="text-xs text-cyan-400 hover:text-cyan-300 font-medium"
                    >
                      + Agregar otro valor
                    </button>
                  </div>
                ) : (
                  <InputCampoSimple
                    campo={campo}
                    value={atributos[campo.nombre] ?? ''}
                    onChange={(nuevo) => handleCampoChange(campo.nombre, nuevo)}
                  />
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Procedencia */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1">
            Fuente de obtención * (3–300 caracteres)
          </label>
          <input
            type="text"
            required
            minLength={3}
            maxLength={300}
            value={fuente}
            onChange={(e) => setFuente(e.target.value)}
            placeholder="Ej. Encabezados de correo / WHOIS público"
            className="w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1">
            Herramienta utilizada * (2–150 caracteres)
          </label>
          <input
            type="text"
            required
            minLength={2}
            maxLength={150}
            value={herramienta}
            onChange={(e) => setHerramienta(e.target.value)}
            placeholder="Ej. Holehe / Sherlock / Navegador"
            className="w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100"
          />
        </div>
      </div>

      <div>
        <label className="block text-xs font-medium text-slate-300 mb-1">
          Notas técnicas (opcional)
        </label>
        <textarea
          rows={2}
          maxLength={5000}
          value={notas}
          onChange={(e) => setNotas(e.target.value)}
          className="w-full bg-slate-950 border border-slate-700 rounded px-3 py-1.5 text-sm text-slate-100"
        />
      </div>

      {esEdicion && (
        <div>
          <label className="block text-xs font-medium text-amber-300 mb-1">
            Motivo de la modificación * (5–500 caracteres, se registrará en custodia)
          </label>
          <input
            type="text"
            required
            minLength={5}
            maxLength={500}
            value={motivo}
            onChange={(e) => setMotivo(e.target.value)}
            placeholder="Explica qué dato se corrige o actualiza..."
            className="w-full bg-slate-950 border border-amber-700/70 rounded px-3 py-1.5 text-sm text-slate-100"
          />
        </div>
      )}

      <div className="flex justify-end gap-2 pt-2">
        <button
          type="button"
          onClick={onCancelar}
          className="px-4 py-1.5 rounded text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={enviando}
          className="px-4 py-1.5 rounded text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white disabled:opacity-50"
        >
          {enviando ? 'Guardando...' : esEdicion ? 'Guardar cambios (Nueva versión)' : 'Registrar evidencia'}
        </button>
      </div>
    </form>
  );
}
