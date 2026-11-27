#!/usr/bin/env python3
"""Plugin de exemplo — contador por membro.

O menor plugin útil possível. Fala JSON-RPC 2.0 em NDJSON sobre stdin/stdout,
nunca vê o token do Discord e só devolve Actions.
"""
import json
import sys

_seq = 0


def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def reply(req_id, result):
    send({"jsonrpc": "2.0", "id": req_id, "result": result})


def fail(req_id, code, message):
    send({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


def log(message, level="info"):
    sys.stderr.write(f"[{level}] {message}\n")
    sys.stderr.flush()


def core(method, params):
    """Chamada síncrona ao core. Serializado: bloqueia até a resposta chegar."""
    global _seq
    _seq += 1
    req_id = f"p{_seq}"
    send({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params})

    while True:
        line = sys.stdin.readline()
        if not line:
            raise RuntimeError("core fechou a conexão")
        msg = json.loads(line)
        if "method" in msg:
            # o core chamando de volta durante nossa espera: só confirmamos
            reply(msg["id"], {"ok": True})
            continue
        if msg.get("id") != req_id:
            continue
        if "error" in msg:
            raise RuntimeError(msg["error"].get("message", "erro no core"))
        return msg.get("result") or {}


def handle_command(params):
    command = params.get("command")
    user_id = str(params.get("userId", "0"))
    guild_id = str(params.get("guildId", "0"))
    key = f"count:{user_id}"

    if command == "contar":
        current = core("kv.get", {"guildId": guild_id, "key": key}).get("value") or 0
        total = current + 1
        core("kv.set", {"guildId": guild_id, "key": key, "value": total})
        milestone = f"\n{total} é um número redondo!" if total % 10 == 0 else ""
        return [{"type": "reply", "content": f"<@{user_id}> chegou a **{total}**.{milestone}"}]

    if command == "contagem":
        total = core("kv.get", {"guildId": guild_id, "key": key}).get("value") or 0
        if total == 0:
            return [{"type": "reply", "content": "Você nunca usou `!contar`. Comece agora."}]
        return [{"type": "reply", "content": f"Você usou `!contar` **{total}** vez(es)."}]

    return [{"type": "reply", "content": f"Comando `{command}` não existe aqui."}]


def main():
    log("contador iniciado")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            log(f"linha inválida: {line[:80]}", "warn")
            continue

        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        try:
            if method == "initialize":
                guilds = params.get("guilds", [])
                log(f"inicializado para {len(guilds)} servidor(es)")
                reply(req_id, {"ok": True})
            elif method == "handleCommand":
                reply(req_id, handle_command(params))
            elif method == "handleEvent":
                reply(req_id, [])
            elif method == "health":
                reply(req_id, {"ok": True, "detail": "contador ativo"})
            elif method == "shutdown":
                reply(req_id, {"ok": True})
                return
            else:
                fail(req_id, -32601, f"método desconhecido: {method}")
        except Exception as exc:  # noqa: BLE001
            log(f"erro em {method}: {exc}", "error")
            fail(req_id, -32000, str(exc))


if __name__ == "__main__":
    main()
