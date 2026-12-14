import React, { useState } from "react";
import { Coffee, CakeSlice, GlassWater, Sandwich } from "lucide-react";
import { money, useList } from "../data";
export default function Carta({ cart, change }) {
  const [q, search] = useState(""),
    [cat, filter] = useState(""),
    [note, say] = useState("");
  const [cats, error] = useList("categorias/");
  const [items, msg] = useList(
    "productos/?disponible=true&search=" +
      encodeURIComponent(q) +
      (cat ? "&categoria=" + cat : ""),
  );
  const count = Object.values(cart).reduce((n, i) => n + i.cantidad, 0);
  function add(p) {
    const cantidad = (cart[p.id]?.cantidad || 0) + 1;
    if (count >= 10 || cantidad > p.stock)
      return say("Llegaste al límite de stock o de 10 unidades.");
    change({ ...cart, [p.id]: { ...p, cantidad } });
    say(p.nombre + " en tu carrito · " + cantidad);
  }
  const visible = items.filter((p) =>
    cats.some((c) => c.activa && c.id === p.categoria),
  );
  return (
    <>
      <section className="hero">
        <small>RETIRO EN CAFETERÍA · 08:00 – 18:00</small>
        <h1>¿Qué se te antoja?</h1>
      </section>
      <div className="row">
        <input
          aria-label="Buscar"
          placeholder="Busca por nombre o código"
          value={q}
          onChange={(e) => search(e.target.value)}
        />
        <select aria-label="Categoría" onChange={(e) => filter(e.target.value)}>
          <option value="">Todas las categorías</option>
          {cats
            .filter((c) => c.activa)
            .map((c) => (
              <option value={c.id} key={c.id}>
                {c.nombre}
              </option>
            ))}
        </select>
      </div>
      <p role="status">
        {error || msg || (!visible.length ? "Sin resultados." : note)}
      </p>
      <div className="grid">
        {visible.map((p) => {
          const Icon =
            {
              Pastelería: CakeSlice,
              "Bebidas frías": GlassWater,
              Sándwiches: Sandwich,
            }[p.categoria_nombre] || Coffee;
          return (
            <article key={p.id}>
              <div className={"art tone" + (p.categoria % 4)}>
                <Icon size={66} strokeWidth={1.2} />
              </div>
              <small>{p.categoria_nombre}</small>
              <h3>{p.nombre}</h3>
              <p>{p.descripcion}</p>
              <div className="row">
                <strong>{money(p.precio)}</strong>
                {p.stock ? (
                  <button onClick={() => add(p)}>+ Agregar</button>
                ) : (
                  <em>Agotado</em>
                )}
              </div>
            </article>
          );
        })}
      </div>
    </>
  );
}
