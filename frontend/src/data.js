import { useEffect, useState } from "react";
import { all } from "./api";
export const money = (n) => "$" + Number(n).toLocaleString("es-CL");
export function useList(url) {
  const [items, set] = useState([]),
    [msg, status] = useState("Cargando…"),
    [version, reload] = useState(0);
  useEffect(() => {
    let active = true;
    status("Cargando…");
    all(url)
      .then((rows) => {
        if (active) {
          set(rows);
          status(rows.length ? "" : "Sin resultados.");
        }
      })
      .catch((e) => {
        if (active) {
          set([]);
          status(e.message);
        }
      });
    return () => {
      active = false;
    };
  }, [url, version]);
  return [items, msg, () => reload((v) => v + 1)];
}
