// API de usuários em Go puro (só biblioteca padrão).
// Rodar: go run api.go   (porta 8000)
package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strconv"
	"strings"
	"sync"
)

type Usuario struct {
	ID    int    `json:"id"`
	Nome  string `json:"nome"`
	Email string `json:"email"`
}

var (
	mu        sync.Mutex
	usuarios  = []Usuario{{1, "Adálisson", "adalisson@exemplo.com"}, {2, "Maria", "maria@exemplo.com"}}
	proximoID = 3
)

func responder(w http.ResponseWriter, status int, obj any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	if obj != nil {
		json.NewEncoder(w).Encode(obj)
	}
}

func idDaRota(path string) (int, bool) {
	partes := strings.Split(strings.Trim(path, "/"), "/")
	if len(partes) == 2 && partes[0] == "usuarios" {
		id, err := strconv.Atoi(partes[1])
		return id, err == nil
	}
	return 0, false
}

func handler(w http.ResponseWriter, r *http.Request) {
	mu.Lock()
	defer mu.Unlock()
	id, temID := idDaRota(r.URL.Path)

	switch {
	case r.Method == "GET" && r.URL.Path == "/health":
		responder(w, 200, map[string]string{"status": "ok"})
	case r.Method == "GET" && r.URL.Path == "/usuarios":
		responder(w, 200, usuarios)
	case r.Method == "GET" && temID:
		for _, u := range usuarios {
			if u.ID == id {
				responder(w, 200, u)
				return
			}
		}
		responder(w, 404, map[string]string{"erro": "usuário não encontrado"})
	case r.Method == "POST" && r.URL.Path == "/usuarios":
		var dados Usuario
		if json.NewDecoder(r.Body).Decode(&dados) != nil || dados.Nome == "" || dados.Email == "" {
			responder(w, 400, map[string]string{"erro": "nome e email são obrigatórios"})
			return
		}
		dados.ID = proximoID
		proximoID++
		usuarios = append(usuarios, dados)
		responder(w, 201, dados)
	case r.Method == "PUT" && temID:
		var dados Usuario
		json.NewDecoder(r.Body).Decode(&dados)
		for i, u := range usuarios {
			if u.ID == id {
				if dados.Nome != "" {
					usuarios[i].Nome = dados.Nome
				}
				if dados.Email != "" {
					usuarios[i].Email = dados.Email
				}
				responder(w, 200, usuarios[i])
				return
			}
		}
		responder(w, 404, map[string]string{"erro": "usuário não encontrado"})
	case r.Method == "DELETE" && temID:
		for i, u := range usuarios {
			if u.ID == id {
				usuarios = append(usuarios[:i], usuarios[i+1:]...)
				responder(w, 204, nil)
				return
			}
		}
		responder(w, 404, map[string]string{"erro": "usuário não encontrado"})
	default:
		responder(w, 404, map[string]string{"erro": "rota não encontrada"})
	}
}

func main() {
	fmt.Println("API de teste em http://localhost:8000")
	http.ListenAndServe(":8000", http.HandlerFunc(handler))
}
