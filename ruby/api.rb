# API de usuários em Ruby puro (TCPServer da biblioteca padrão, sem gems).
# Rodar: ruby api.rb   (porta 8000)
require "socket"
require "json"

$usuarios = [
  { "id" => 1, "nome" => "Adálisson", "email" => "adalisson@exemplo.com" },
  { "id" => 2, "nome" => "Maria", "email" => "maria@exemplo.com" },
]
$proximo_id = 3

STATUS = { 200 => "OK", 201 => "Created", 204 => "No Content",
           400 => "Bad Request", 404 => "Not Found" }

def responder(cliente, status, obj = nil)
  body = obj.nil? ? "" : JSON.generate(obj)
  cliente.write "HTTP/1.1 #{status} #{STATUS[status]}\r\n" \
                "Content-Type: application/json; charset=utf-8\r\n" \
                "Content-Length: #{body.bytesize}\r\nConnection: close\r\n\r\n#{body}"
end

server = TCPServer.new("0.0.0.0", 8000)
puts "API de teste em http://localhost:8000"

loop do
  cliente = server.accept
  begin
    linha = cliente.gets
    next if linha.nil?
    metodo, rota = linha.split(" ")[0..1]
    rota = rota.split("?")[0]
    tamanho = 0
    while (header = cliente.gets) && header != "\r\n"
      tamanho = header.split(":")[1].to_i if header.downcase.start_with?("content-length")
    end
    bruto = tamanho > 0 ? cliente.read(tamanho) : ""
    body = begin
      bruto.empty? ? {} : JSON.parse(bruto)
    rescue JSON::ParserError
      nil
    end
    match = rota.match(%r{^/usuarios/(\d+)$})
    id = match ? match[1].to_i : nil

    case [metodo, rota]
    when ["GET", "/health"]
      responder(cliente, 200, { "status" => "ok" })
    when ["GET", "/usuarios"]
      responder(cliente, 200, $usuarios)
    when ["POST", "/usuarios"]
      if body.nil? || !body["nome"] || !body["email"]
        responder(cliente, 400, { "erro" => "nome e email são obrigatórios" })
      else
        novo = { "id" => $proximo_id, "nome" => body["nome"], "email" => body["email"] }
        $proximo_id += 1
        $usuarios << novo
        responder(cliente, 201, novo)
      end
    else
      u = id.nil? ? nil : $usuarios.find { |x| x["id"] == id }
      if id.nil?
        responder(cliente, 404, { "erro" => "rota não encontrada" })
      elsif metodo == "GET"
        u ? responder(cliente, 200, u) : responder(cliente, 404, { "erro" => "usuário não encontrado" })
      elsif metodo == "PUT"
        if u.nil?
          responder(cliente, 404, { "erro" => "usuário não encontrado" })
        else
          u["nome"] = body["nome"] if body && body["nome"]
          u["email"] = body["email"] if body && body["email"]
          responder(cliente, 200, u)
        end
      elsif metodo == "DELETE"
        if u.nil?
          responder(cliente, 404, { "erro" => "usuário não encontrado" })
        else
          $usuarios.delete(u)
          responder(cliente, 204)
        end
      else
        responder(cliente, 404, { "erro" => "rota não encontrada" })
      end
    end
  ensure
    cliente.close
  end
end
