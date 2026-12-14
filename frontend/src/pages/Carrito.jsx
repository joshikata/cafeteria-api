import React, { useState } from "react";
import { api } from "../api";
import { money } from "../data";
import { Link } from "react-router-dom";
export default function Carrito({ cart, change }) {
  const [msg, say] = useState(""),
    [busy, wait] = useState(false);
  const rows = Object.values(cart),
    total = rows.reduce((s, p) => s + p.precio * p.cantidad, 0);
  function adjust(p, d) {
    let next = { ...cart };
    if (
      d > 0 &&
      (rows.reduce((n, x) => n + x.cantidad, 0) >= 10 || p.cantidad >= p.stock)
    )
      return say("Límite de unidades alcanzado.");
    next[p.id] = { ...p, cantidad: p.cantidad + d };
    if (!next[p.id].cantidad) delete next[p.id];
    change(next);
    say("");
  }
  async function submit(e) {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.currentTarget));
    data.productos = rows.map((p) => ({
      producto: p.id,
      cantidad: p.cantidad,
    }));
    wait(true);
    say("Confirmando…");
    try {
      const r = await api("pedidos/", "POST", data);
      change({});
      say("Pedido #" + r.id + " confirmado · " + money(r.total));
    } catch (err) {
      say(err.message);
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <h2>Tu carrito</h2>
      {rows.length ? (
        <form onSubmit={submit}>
          {rows.map((p) => (
            <div className="row" key={p.id}>
              <strong>
                {p.nombre} · {money(p.precio * p.cantidad)}
              </strong>
              <button
                type="button"
                disabled={busy}
                onClick={() => adjust(p, -1)}
              >
                −
              </button>
              {p.cantidad}
              <button
                type="button"
                disabled={busy}
                onClick={() => adjust(p, 1)}
              >
                +
              </button>
            </div>
          ))}
          <h3>Total estimado · {money(total)}</h3>
          <label>
            Retiro de hoy · mínimo 20 minutos de anticipación
            <input
              type="time"
              min="08:00"
              max="18:00"
              required
              name="hora_retiro"
            />
          </label>
          <label>
            Observación opcional
            <input name="observacion" maxLength={500} />
          </label>
          <button disabled={busy}>Confirmar pedido</button>
        </form>
      ) : (
        <Link to={msg ? "/pedidos" : "/catalogo"}>
          {msg ? "Ver mis pedidos" : "Carrito vacío · Ir a la carta"}
        </Link>
      )}
      <p role="status">{msg}</p>
    </>
  );
}
