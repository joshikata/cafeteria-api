import React, { useState } from "react";
import { api } from "../api";
import { money, useList } from "../data";
const names = {
  pendiente: "Pendiente",
  preparacion: "En preparación",
  listo: "Listo",
  entregado: "Entregado",
  cancelado: "Cancelado",
};
const next = {
  pendiente: "Preparar",
  preparacion: "Marcar listo",
  listo: "Entregar",
};
export default function Pedidos({ staff }) {
  const [filter, set] = useState(""),
    [note, say] = useState(""),
    [busy, wait] = useState(false);
  const [rows, msg, reload] = useList(
    "pedidos/" + (filter ? "?estado=" + filter : ""),
  );
  async function act(p) {
    if (!staff && !confirm("¿Cancelar el pedido #" + p.id + "?")) return;
    wait(true);
    say("Actualizando…");
    try {
      const r = await api(
        "pedidos/" + p.id + "/" + (staff ? "avanzar" : "cancelar") + "/",
        "POST",
      );
      say("Pedido #" + p.id + " · " + r.estado_nombre);
    } catch (e) {
      say(e.message);
    } finally {
      reload();
      wait(false);
    }
  }
  return (
    <>
      <h2>{staff ? "Pedidos de hoy" : "Mis pedidos"}</h2>
      <div className="row">
        {staff && (
          <select aria-label="Estado" onChange={(e) => set(e.target.value)}>
            <option value="">Todos los estados</option>
            {Object.entries(names).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        )}
        <button onClick={reload}>Actualizar</button>
      </div>
      <p role="status">
        {note} {msg}
      </p>
      {rows.map((p) => (
        <article key={p.id}>
          <small>
            {new Date(p.fecha).toLocaleDateString("es-CL")} · {p.cliente}
          </small>
          <h3>
            #{p.id} · {p.estado_nombre} · Retiro {p.hora_retiro.slice(0, 5)}
          </h3>
          {p.detalles.map((d) => (
            <p key={d.id}>
              {d.cantidad} × {d.producto_nombre} · {money(d.subtotal)}
            </p>
          ))}
          <p>{p.observacion}</p>
          <div className="row">
            <strong>{money(p.total)}</strong>
            {(staff ? next[p.estado] : p.estado === "pendiente") && (
              <button disabled={busy || !!msg} onClick={() => act(p)}>
                {staff ? next[p.estado] : "Cancelar pedido"}
              </button>
            )}
          </div>
        </article>
      ))}
    </>
  );
}
