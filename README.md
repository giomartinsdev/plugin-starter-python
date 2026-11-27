# plugin starter — Python

Plugin de exemplo mínimo para a [plugin platform](https://github.com/giomartinsdev/discord-plugin-platform). Conta quantas vezes
cada membro usou `!contar`.

## Rodar

```bash
git clone https://github.com/giomartinsdev/discord-plugin-platform
git clone https://github.com/giomartinsdev/plugin-starter-python
cd discord-plugin-platform

node core/cli.js conformance ../plugin-starter-python
node core/cli.js install ../plugin-starter-python
node core/cli.js simulate contador contar

# ou direto, sem o core, para ver o protocolo:
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"guilds":[]}}' \
  '{"jsonrpc":"2.0","id":2,"method":"handleCommand","params":{"command":"contagem","userId":"1","guildId":"1"}}' \
  | python3 ../plugin-starter-python/main.py
```

## Comandos de teste

| comando | resposta esperada |
|---|---|
| `!contar` | `<@1> chegou a **1**.` e, a cada 10, mais `10 é um número redondo!` |
| `!contagem` | `Você usou !contar **1** vez(es).` |
| `!contagem` (primeira vez) | `Você nunca usou !contar. Comece agora.` |
| `!outro` | `Comando outro não existe aqui.` |

## O contrato

- `stdout`: JSON-RPC 2.0, uma mensagem por linha. Nada mais.
- `stderr`: log livre.
- O plugin nunca recebe o token do Discord. Devolve `Action[]` e o core executa.
- `kv.get`/`kv.set` exigem a capability `kv`, aprovada por servidor.

O spec completo do protocolo (`PROTOCOL.md`) fica no repositório da plataforma, `giomartinsdev/discord-plugin-platform` (privado).

## Esqueleto

```python
for line in sys.stdin:
    req = json.loads(line)
    method = req["method"]
    if method == "initialize":
        result = {"ok": True}
    elif method == "handleCommand":
        result = [{"type": "reply", "content": "pong"}]
    print(json.dumps({"jsonrpc": "2.0", "id": req["id"], "result": result}), flush=True)
```

É isso. Sem SDK, sem dependência, sem build.
