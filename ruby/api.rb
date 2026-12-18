# API de usuários em Ruby puro (WEBrick vem com o Ruby; em versões novas: gem install webrick).
# Rodar: ruby api.rb   (porta 8000)
require "webrick"
require "json"

$usuarios = [
  { "id" => 1, "nome" => "Adálisson", "email" => "adalisson@exemplo.com" },
  { "id" => 2, "nome" => "Maria", "email" => "maria@exemplo.com" },
]
$proximo_id = 3

def responder(res, status, obj = nil)
  res.status = status
  res["Content-Type"] = "application/json; charset=utf-8"
  res.body = obj.nil? ? "" : JSON.generate(obj)
end

server = WEBrick::HTTPServer.new(Port: 8000, Logger: WEBrick::Log.new(File::NULL),
                                 AccessLog: [])
server.mount_proc "/" do |req, res|
  rota = req.path
  match = rota.match(%r{^/usuarios/(\d+)$})
  id = match ? match[1].to_i : nil
  body = begin
    req.body && !req.body.empty? ? JSON.parse(req.body) : {}
  rescue JSON::ParserError
    nil
  end

  case [req.request_method, rota]
  when ["GET", "/health"]
    responder(res, 200, { "status" => "ok" })
  when ["GET", "/usuarios"]
    responder(res, 200, $usuarios)
  when ["POST", "/usuarios"]
    if body.nil? || !body["nome"] || !body["email"]
      responder(res, 400, { "erro" => "nome e email são obrigatórios" })
    else
      novo = { "id" => $proximo_id, "nome" => body["nome"], "email" => body["email"] }
      $proximo_id += 1
      $usuarios << novo
      responder(res, 201, novo)
    end
  else
    if id.nil?
      responder(res, 404, { "erro" => "rota não encontrada" })
    else
      u = $usuarios.find { |x| x["id"] == id }
      case req.request_method
      when "GET"
        u ? responder(res, 200, u) : responder(res, 404, { "erro" => "usuário não encontrado" })
      when "PUT"
        if u.nil?
          responder(res, 404, { "erro" => "usuário não encontrado" })
        else
          u["nome"] = body["nome"] if body && body["nome"]
          u["email"] = body["email"] if body && body["email"]
          responder(res, 200, u)
        end
      when "DELETE"
        if u.nil?
          responder(res, 404, { "erro" => "usuário não encontrado" })
        else
          $usuarios.delete(u)
          responder(res, 204)
        end
      else
        responder(res, 404, { "erro" => "rota não encontrada" })
      end
    end
  end
end

trap("INT") { server.shutdown }
puts "API de teste em http://localhost:8000"
server.start
