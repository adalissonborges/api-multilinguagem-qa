// API de usuários em Node.js puro, sem dependências.
// Rodar: node api.js   (porta 8000)
const http = require("http");

let usuarios = [
  { id: 1, nome: "Adálisson", email: "adalisson@exemplo.com" },
  { id: 2, nome: "Maria", email: "maria@exemplo.com" },
];
let proximoId = 3;

function json(res, status, obj) {
  const body = obj === undefined ? "" : JSON.stringify(obj);
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
  res.end(body);
}

function lerBody(req) {
  return new Promise((resolve) => {
    let dados = "";
    req.on("data", (c) => (dados += c));
    req.on("end", () => {
      try { resolve(dados ? JSON.parse(dados) : {}); }
      catch { resolve(null); }
    });
  });
}

const server = http.createServer(async (req, res) => {
  const rota = req.url.split("?")[0];
  const match = rota.match(/^\/usuarios\/(\d+)$/);
  const id = match ? Number(match[1]) : null;

  if (req.method === "GET" && rota === "/health")
    return json(res, 200, { status: "ok" });

  if (req.method === "GET" && rota === "/usuarios")
    return json(res, 200, usuarios);

  if (req.method === "GET" && id !== null) {
    const u = usuarios.find((u) => u.id === id);
    return u ? json(res, 200, u) : json(res, 404, { erro: "usuário não encontrado" });
  }

  if (req.method === "POST" && rota === "/usuarios") {
    const dados = await lerBody(req);
    if (!dados || !dados.nome || !dados.email)
      return json(res, 400, { erro: "nome e email são obrigatórios" });
    const novo = { id: proximoId++, nome: dados.nome, email: dados.email };
    usuarios.push(novo);
    return json(res, 201, novo);
  }

  if (req.method === "PUT" && id !== null) {
    const dados = (await lerBody(req)) || {};
    const u = usuarios.find((u) => u.id === id);
    if (!u) return json(res, 404, { erro: "usuário não encontrado" });
    if (dados.nome) u.nome = dados.nome;
    if (dados.email) u.email = dados.email;
    return json(res, 200, u);
  }

  if (req.method === "DELETE" && id !== null) {
    const i = usuarios.findIndex((u) => u.id === id);
    if (i === -1) return json(res, 404, { erro: "usuário não encontrado" });
    usuarios.splice(i, 1);
    return json(res, 204);
  }

  return json(res, 404, { erro: "rota não encontrada" });
});

server.listen(8000, () => console.log("API de teste em http://localhost:8000"));
