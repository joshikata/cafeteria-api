const base = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api"
).replace(/\/+$/, "");
let refreshing;
export function logout() {
  sessionStorage.removeItem("fiores");
  location.replace("/login");
}
function tokens() {
  return JSON.parse(sessionStorage.getItem("fiores") || "{}");
}
async function send(path, method, body, access) {
  const headers = { Accept: "application/json" };
  if (body) headers["Content-Type"] = "application/json";
  if (access) headers.Authorization = "Bearer " + access;
  const res = await fetch(base + "/" + path, {
    method,
    headers,
    body: JSON.stringify(body),
  });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok || (!data && res.status !== 204)) {
    const message =
      data?.detail ||
      Object.entries(data || {})
        .map(
          ([k, v]) =>
            k + " · " + (typeof v === "object" ? JSON.stringify(v) : v),
        )
        .join(" ") ||
      "Error HTTP " + res.status;
    throw Object.assign(new Error(message), {
      status: res.status,
      fields: data || {},
    });
  }
  return data;
}
export async function login(body) {
  const pair = await send("auth/login/", "POST", body);
  sessionStorage.setItem("fiores", JSON.stringify(pair));
}
export async function api(path, method = "GET", body) {
  const old = tokens();
  try {
    return await send(path, method, body, old.access);
  } catch (err) {
    if (err.status !== 401) throw err;
    try {
      if (tokens().access === old.access) {
        refreshing ??= send("auth/refresh/", "POST", { refresh: old.refresh })
          .then((data) =>
            sessionStorage.setItem(
              "fiores",
              JSON.stringify({ ...old, ...data }),
            ),
          )
          .finally(() => {
            refreshing = null;
          });
        await refreshing;
      }
      return await send(path, method, body, tokens().access);
    } catch (e) {
      if (
        ([400, 401].includes(e.status) && tokens().access === old.access) ||
        e.status === 401
      )
        logout();
      throw e;
    }
  }
}
export async function all(path) {
  const items = [];
  let page = 1,
    data;
  do {
    data = await api(
      path + (path.includes("?") ? "&" : "?") + "page=" + page++,
    );
    items.push(...data.results);
  } while (data.next);
  return items;
}
