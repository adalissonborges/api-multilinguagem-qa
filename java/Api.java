// API de usuários em Java puro (HttpServer do próprio JDK, sem framework).
// Rodar: java Api.java   (porta 8000) — precisa JDK 11+
import com.sun.net.httpserver.*;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

public class Api {
    record Usuario(int id, String nome, String email) {}

    static List<Usuario> usuarios = new ArrayList<>(List.of(
        new Usuario(1, "Adálisson", "adalisson@exemplo.com"),
        new Usuario(2, "Maria", "maria@exemplo.com")));
    static int proximoId = 3;

    static String json(Usuario u) {
        return "{\"id\":" + u.id() + ",\"nome\":\"" + u.nome() + "\",\"email\":\"" + u.email() + "\"}";
    }
    static void responder(HttpExchange ex, int status, String body) throws IOException {
        byte[] b = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        ex.sendResponseHeaders(status, status == 204 ? -1 : b.length);
        if (status != 204) ex.getResponseBody().write(b);
        ex.close();
    }
    static String campo(String body, String nome) {
        Matcher m = Pattern.compile("\"" + nome + "\"\\s*:\\s*\"([^\"]*)\"").matcher(body);
        return m.find() ? m.group(1) : null;
    }

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress(8000), 0);
        server.createContext("/", ex -> {
            String rota = ex.getRequestURI().getPath();
            String metodo = ex.getRequestMethod();
            String body = new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
            Matcher m = Pattern.compile("^/usuarios/(\\d+)$").matcher(rota);
            Integer id = m.matches() ? Integer.valueOf(m.group(1)) : null;

            if (metodo.equals("GET") && rota.equals("/health")) {
                responder(ex, 200, "{\"status\":\"ok\"}");
            } else if (metodo.equals("GET") && rota.equals("/usuarios")) {
                String lista = String.join(",", usuarios.stream().map(Api::json).toList());
                responder(ex, 200, "[" + lista + "]");
            } else if (metodo.equals("POST") && rota.equals("/usuarios")) {
                String nome = campo(body, "nome"), email = campo(body, "email");
                if (nome == null || email == null) {
                    responder(ex, 400, "{\"erro\":\"nome e email são obrigatórios\"}");
                } else {
                    Usuario novo = new Usuario(proximoId++, nome, email);
                    usuarios.add(novo);
                    responder(ex, 201, json(novo));
                }
            } else if (id != null && metodo.equals("GET")) {
                Optional<Usuario> u = usuarios.stream().filter(x -> x.id() == id).findFirst();
                if (u.isPresent()) responder(ex, 200, json(u.get()));
                else responder(ex, 404, "{\"erro\":\"usuário não encontrado\"}");
            } else if (id != null && metodo.equals("PUT")) {
                boolean achou = false;
                for (int i = 0; i < usuarios.size(); i++) {
                    Usuario u = usuarios.get(i);
                    if (u.id() == id) {
                        String nome = campo(body, "nome"), email = campo(body, "email");
                        Usuario novo = new Usuario(id,
                            nome != null ? nome : u.nome(),
                            email != null ? email : u.email());
                        usuarios.set(i, novo);
                        responder(ex, 200, json(novo));
                        achou = true;
                    }
                }
                if (!achou) responder(ex, 404, "{\"erro\":\"usuário não encontrado\"}");
            } else if (id != null && metodo.equals("DELETE")) {
                boolean removeu = usuarios.removeIf(x -> x.id() == id);
                if (removeu) responder(ex, 204, "");
                else responder(ex, 404, "{\"erro\":\"usuário não encontrado\"}");
            } else {
                responder(ex, 404, "{\"erro\":\"rota não encontrada\"}");
            }
        });
        System.out.println("API de teste em http://localhost:8000");
        server.start();
    }
}
