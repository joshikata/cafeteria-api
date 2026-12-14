import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";

import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Navigate,
} from "react-router-dom";

import {
  Coffee,
  LogOut,
  ShoppingBag,
} from "lucide-react";

import { login, api, logout } from "./api";

import "./style.css";


// ==========================================
// CARGA DE PÁGINAS
// ==========================================

const screens = import.meta.glob("./pages/*.jsx", {
  eager: true,
});

function screen(name, props) {
  const Page = screens["./pages/" + name + ".jsx"]?.default;

  return Page ? (
    <Page {...props} />
  ) : (
    <p>Módulo pendiente</p>
  );
}


// ==========================================
// INICIO DE SESIÓN
// ==========================================

function Login({ start }) {

  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {

    e.preventDefault();

    setLoading(true);
    setMsg("Ingresando...");

    try {

      const datos = Object.fromEntries(
        new FormData(e.currentTarget)
      );

      await login(datos);

      await start();

    } catch (err) {

      if (err.status === 401) {
        setMsg("Usuario o contraseña incorrectos.");
      } else {
        setMsg("No se pudo conectar con el servidor.");
      }

    } finally {

      setLoading(false);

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

        <small>BIENVENIDOS A FIORES</small>

        <h2>Inicia sesión</h2>

        <label>
          Usuario

          <input
            name="username"
            placeholder="Ingresa tu usuario"
            autoComplete="username"
            required
          />

        </label>

        <label>
          Contraseña

          <input
            name="password"
            type="password"
            placeholder="Ingresa tu contraseña"
            autoComplete="current-password"
            required
          />

        </label>

        <button type="submit" disabled={loading}>

          {loading ? "Ingresando..." : "Ingresar →"}

        </button>

        <p role="status">{msg}</p>

      </form>

    </main>
  );
}


// ==========================================
// APLICACIÓN PRINCIPAL
// ==========================================

function App() {

  const [user, setUser] = useState(null);

  const [loading, setLoading] = useState(
    Boolean(sessionStorage.getItem("fiores"))
  );

  const [cart, change] = useState({});

  const [failed, setFailed] = useState(false);


  // ========================================
  // OBTENER USUARIO AUTENTICADO
  // ========================================

  async function start() {

    const usuario = await api("me/");

    setUser(usuario);

  }


  // ========================================
  // RECUPERAR SESIÓN
  // ========================================

  useEffect(() => {

    if (sessionStorage.getItem("fiores")) {

      start()
        .catch(() => setFailed(true))
        .finally(() => setLoading(false));

    }

  }, []);


  // ========================================
  // ESTADO DE CARGA
  // ========================================

  if (loading) {

    return (
      <main>

        <h2>Cargando sesión...</h2>

      </main>
    );

  }


  // ========================================
  // ERROR DE CONEXIÓN
  // ========================================

  if (failed) {

    return (
      <main>

        <h2>Error de conexión</h2>

        <p>
          No se pudo establecer conexión con el servidor.
        </p>

        <button onClick={logout}>
          Volver al inicio
        </button>

      </main>
    );

  }


  // ========================================
  // USUARIO SIN AUTENTICACIÓN
  // ========================================

  if (!user) {

    return (
      <Routes>

        <Route
          path="/login"
          element={<Login start={start} />}
        />

        <Route
          path="*"
          element={<Navigate replace to="/login" />}
        />

      </Routes>
    );

  }


  // ========================================
  // IDENTIFICACIÓN DE ROLES
  // ========================================

  const encargado = user.rol === "encargado";

  const barista = user.rol === "barista";

  const cliente = user.rol === "cliente";

  // Encargado y barista pueden gestionar pedidos
  const staff = encargado || barista;


  // ========================================
  // PÁGINA INICIAL SEGÚN ROL
  // ========================================

  let home = "/catalogo";

  if (encargado) {

    home = "/productos";

  } else if (barista) {

    home = "/pedidos";

  }


  // ========================================
  // PROPIEDADES DE LOS COMPONENTES
  // ========================================

  const props = {
    staff,
    encargado,
    barista,
    cliente,
    user,
    cart,
    change,
  };


  // ========================================
  // CONTADOR DEL CARRITO
  // ========================================

  const cantidadCarrito = Object.values(cart).reduce(
    (total, producto) => total + producto.cantidad,
    0
  );


  // ========================================
  // ACCESO DENEGADO
  // ========================================

  const denied = (

    <article>

      <h2>Acceso denegado</h2>

      <p>
        No tienes permisos para acceder a esta sección.
      </p>

      <NavLink to={home}>
        Volver al inicio
      </NavLink>

    </article>

  );


  // ========================================
  // INTERFAZ PRINCIPAL
  // ========================================

  return (

    <>

      <header>

        {/* LOGOTIPO */}

        <b>

          <Coffee size={28} />

          Fiores

        </b>


        {/* MENÚ DE NAVEGACIÓN */}

        <nav>

          {/* MENÚ CLIENTE */}

          {cliente && (

            <NavLink to="/catalogo">
              Carta
            </NavLink>

          )}


          {/* MENÚ ENCARGADO */}

          {encargado && (

            <NavLink to="/productos">
              Productos
            </NavLink>

          )}


          {/* PEDIDOS SEGÚN ROL */}

          <NavLink to="/pedidos">

            {staff ? "Pedidos de hoy" : "Mis pedidos"}

          </NavLink>


          {/* CARRITO EXCLUSIVO DEL CLIENTE */}

          {cliente && (

            <NavLink to="/carrito">

              <ShoppingBag size={17} />

              {cantidadCarrito}

            </NavLink>

          )}

        </nav>


        {/* USUARIO CONECTADO */}

        <span>

          {user.username} · {user.rol}

        </span>


        {/* CERRAR SESIÓN */}

        <button
          aria-label="Cerrar sesión"
          title="Cerrar sesión"
          onClick={logout}
        >

          <LogOut size={17} />

        </button>

      </header>


      {/* RUTAS PROTEGIDAS */}

      <main>

        <Routes>

          {/* ADMINISTRACIÓN DE PRODUCTOS */}

          <Route
            path="/productos"
            element={
              encargado
                ? screen("Productos", props)
                : denied
            }
          />


          {/* CATÁLOGO DEL CLIENTE */}

          <Route
            path="/catalogo"
            element={
              cliente
                ? screen("Carta", props)
                : denied
            }
          />


          {/* CARRITO */}

          <Route
            path="/carrito"
            element={
              cliente
                ? screen("Carrito", props)
                : denied
            }
          />


          {/* PEDIDOS */}

          <Route
            path="/pedidos"
            element={
              cliente || staff
                ? screen("Pedidos", props)
                : denied
            }
          />


          {/* REDIRECCIÓN AUTOMÁTICA */}

          <Route
            path="*"
            element={<Navigate replace to={home} />}
          />

        </Routes>

      </main>

    </>

  );

}


// ==========================================
// INICIALIZACIÓN DE REACT
// ==========================================

createRoot(document.getElementById("root")).render(

  <BrowserRouter>

    <App />

  </BrowserRouter>

);