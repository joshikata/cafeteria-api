import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Navigate,
} from "react-router-dom";
import { Coffee, LogOut, ShoppingBag } from "lucide-react";
import { login, api, logout } from "./api";
import "./style.css";

const screens = import.meta.glob("./pages/*.jsx", { eager: true });
function screen(name, props) {
  const Page = screens["./pages/" + name + ".jsx"]?.default;
  return Page ? <Page {...props} /> : <p>Módulo pendiente</p>;
}
function Login({ start }) {
  const [msg, set] = useState("");
  async function submit(e) {
    e.preventDefault();
    set("Ingresando…");
    try {
      await login(Object.fromEntries(new FormData(e.currentTarget)));
      await start();
    } catch (err) {
      set(
        err.status === 401
          ? "Usuario o contraseña incorrectos."
          : "Revisa que Django esté activo y permita este origen.",
      );
    }
  }
  return (
    <main className="login">
      <section className="hero">
        <Coffee size={64} />
        <h1>Fiores</h1>
        <small>CAFETERÍA DE CAMPUS</small>
      </section>
      <form onSubmit={submit}>
        <small>BIENVENIDA A FIORES</small>
        <h2>Inicia sesión</h2>
        <label>
          Usuario
          <input name="username" autoComplete="username" required />
        </label>
        <label>
          Contraseña
          <input
            name="password"
            type="password"
            autoComplete="current-password"
            required
          />
        </label>
        <button disabled={msg === "Ingresando…"}>Ingresar →</button>
        <p role="status">{msg}</p>
      </form>
    </main>
  );
}
function App() {
  const [user, set] = useState(null),
    [loading, wait] = useState(!!sessionStorage.fiores);
  const [cart, change] = useState({});
  const [failed, fail] = useState(false);
  async function start() {
    set(await api("me/"));
  }
  useEffect(() => {
    if (sessionStorage.fiores)
      start()
        .catch(() => fail(true))
        .finally(() => wait(false));
  }, []);
  if (loading) return <main>Cargando sesión…</main>;
  if (failed)
    return (
      <main>
        Error de conexión. <button onClick={logout}>Volver al inicio</button>
      </main>
    );
  if (!user)
    return (
      <Routes>
        <Route path="/login" element={<Login start={start} />} />
        <Route path="*" element={<Navigate replace to="/login" />} />
      </Routes>
    );
  const staff = user.rol === "encargado";
  const home = staff ? "/productos" : "/catalogo";
  const props = { staff, cart, change };
  const denied = <h2>Acceso denegado</h2>;
  return (
    <>
      <header>
        <b>
          <Coffee /> Fiores
        </b>
        <nav>
          <NavLink to={home}>{staff ? "Productos" : "Carta"}</NavLink>
          <NavLink to="/pedidos">
            {staff ? "Pedidos de hoy" : "Mis pedidos"}
          </NavLink>
          {!staff && (
            <NavLink to="/carrito">
              <ShoppingBag size={17} />{" "}
              {Object.values(cart).reduce((s, i) => s + i.cantidad, 0)}
            </NavLink>
          )}
        </nav>
        <span>
          {user.username} · {user.rol}
        </span>
        <button aria-label="Cerrar sesión" onClick={logout}>
          <LogOut size={17} />
        </button>
      </header>
      <main>
        <Routes>
          <Route
            path="/productos"
            element={staff ? screen("Productos", props) : denied}
          />
          <Route
            path="/catalogo"
            element={staff ? denied : screen("Carta", props)}
          />
          <Route
            path="/carrito"
            element={staff ? denied : screen("Carrito", props)}
          />
          <Route path="/pedidos" element={screen("Pedidos", props)} />
          <Route path="*" element={<Navigate replace to={home} />} />
        </Routes>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
);
