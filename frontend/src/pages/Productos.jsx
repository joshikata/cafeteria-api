import React, { useState } from "react";
import { api } from "../api";
import { money, useList } from "../data";
export default function Productos() {
  const [rows, msg, reload] = useList("productos/"),
    [cats, error] = useList("categorias/");
  const [p, edit] = useState(null),
    [errors, mark] = useState({}),
    [note, say] = useState(""),
    [busy, wait] = useState(false);
  function open(item) {
    edit(item);
    mark({});
    say("");
    window.scrollTo(0, 0);
  }
  async function save(item, body) {
    if (!body && !confirm("¿Eliminar " + item.nombre + "?")) return;
    wait(true);
    mark({});
    say("Procesando…");
    try {
      await api(
        "productos/" + (item.id ? item.id + "/" : ""),
        !body ? "DELETE" : item.id ? "PATCH" : "POST",
        body,
      );
      say(!body ? "Producto eliminado." : "Producto guardado.");
      edit(null);
      reload();
    } catch (e) {
      mark(e.fields || {});
      say(e.message);
    } finally {
      wait(false);
    }
  }
  function submit(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    body.disponible = !!body.disponible;
    if (p.id)
      for (const k of Object.keys(body))
        if (String(p[k]) === String(body[k])) delete body[k];
    save(p, body);
  }
  const err = (k) => <em>{errors[k]?.[0]}</em>;
  return (
    <>
      <h2>Productos</h2>
      <button disabled={busy} onClick={() => open({ disponible: true })}>
        + Nuevo producto
      </button>
      <p role="status">
        {note} {msg} {error}
      </p>
      {p && (
        <form key={p.id || "new"} onSubmit={submit}>
          <h3>{p.id ? "Editar" : "Crear"} producto</h3>
          {Object.entries({
            codigo: "Código CAF-000",
            nombre: "Nombre",
            descripcion: "Descripción",
            precio: "Precio en pesos",
            stock: "Stock",
          }).map(([k, title]) => (
            <label key={k}>
              {title}
              <input
                name={k}
                type={["stock", "precio"].includes(k) ? "number" : "text"}
                defaultValue={p[k] ?? ""}
                required={k !== "descripcion"}
              />
              {err(k)}
            </label>
          ))}
          <label>
            Categoría
            <select name="categoria" required defaultValue={p.categoria || ""}>
              <option value="">Selecciona</option>
              {cats.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.nombre}
                </option>
              ))}
            </select>
            {err("categoria")}
          </label>
          <label>
            <input
              type="checkbox"
              name="disponible"
              defaultChecked={p.disponible}
            />{" "}
            Disponible{err("disponible")}
          </label>
          <button disabled={busy}>Guardar</button>{" "}
          <button type="button" disabled={busy} onClick={() => open(null)}>
            Cancelar
          </button>
        </form>
      )}
      {rows.map((item) => (
        <article key={item.id}>
          <small>
            {item.codigo} · {item.categoria_nombre}
          </small>
          <div className="row">
            <strong>
              {item.nombre} · {money(item.precio)}
            </strong>
            <span>
              Stock {item.stock} · {item.disponible ? "Disponible" : "Pausado"}
            </span>
            <button disabled={busy} onClick={() => open(item)}>
              Editar
            </button>
            <button
              className="delete"
              disabled={busy}
              onClick={() => save(item)}
            >
              Eliminar
            </button>
          </div>
        </article>
      ))}
    </>
  );
}
