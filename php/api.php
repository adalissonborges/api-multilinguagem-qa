<?php
// API de usuários em PHP puro, sem framework.
// Rodar: php -S localhost:8000 api.php
// Estado em arquivo JSON, porque cada requisição reinicia o script.

$arquivo = __DIR__ . '/dados.json';
if (!file_exists($arquivo)) {
    file_put_contents($arquivo, json_encode([
        'proximo_id' => 3,
        'usuarios' => [
            ['id' => 1, 'nome' => 'Adálisson', 'email' => 'adalisson@exemplo.com'],
            ['id' => 2, 'nome' => 'Maria', 'email' => 'maria@exemplo.com'],
        ],
    ]));
}
$estado = json_decode(file_get_contents($arquivo), true);
$usuarios = &$estado['usuarios'];

function responder($status, $obj = null) {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    if ($obj !== null) echo json_encode($obj, JSON_UNESCAPED_UNICODE);
    exit;
}
function salvar($arquivo, $estado) {
    file_put_contents($arquivo, json_encode($estado, JSON_UNESCAPED_UNICODE));
}

$rota = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$metodo = $_SERVER['REQUEST_METHOD'];
$id = null;
if (preg_match('#^/usuarios/(\d+)$#', $rota, $m)) $id = (int) $m[1];
$body = json_decode(file_get_contents('php://input'), true) ?: [];

if ($metodo === 'GET' && $rota === '/health') responder(200, ['status' => 'ok']);
if ($metodo === 'GET' && $rota === '/usuarios') responder(200, $usuarios);

if ($metodo === 'GET' && $id !== null) {
    foreach ($usuarios as $u) if ($u['id'] === $id) responder(200, $u);
    responder(404, ['erro' => 'usuário não encontrado']);
}
if ($metodo === 'POST' && $rota === '/usuarios') {
    if (empty($body['nome']) || empty($body['email']))
        responder(400, ['erro' => 'nome e email são obrigatórios']);
    $novo = ['id' => $estado['proximo_id']++, 'nome' => $body['nome'], 'email' => $body['email']];
    $usuarios[] = $novo;
    salvar($arquivo, $estado);
    responder(201, $novo);
}
if ($metodo === 'PUT' && $id !== null) {
    foreach ($usuarios as &$u) {
        if ($u['id'] === $id) {
            if (!empty($body['nome'])) $u['nome'] = $body['nome'];
            if (!empty($body['email'])) $u['email'] = $body['email'];
            salvar($arquivo, $estado);
            responder(200, $u);
        }
    }
    responder(404, ['erro' => 'usuário não encontrado']);
}
if ($metodo === 'DELETE' && $id !== null) {
    foreach ($usuarios as $i => $u) {
        if ($u['id'] === $id) {
            array_splice($usuarios, $i, 1);
            salvar($arquivo, $estado);
            responder(204);
        }
    }
    responder(404, ['erro' => 'usuário não encontrado']);
}
responder(404, ['erro' => 'rota não encontrada']);
