from __future__ import annotations

import asyncio
import json
import os

from dotenv import load_dotenv

load_dotenv()

from agents import Runner, SQLiteSession  # noqa: E402

from agent_core import build_agent  # noqa: E402
from config import get_settings  # noqa: E402
from permissions import ensure_runtime_dirs  # noqa: E402


def _approval_prompt(name: str, arguments: str | None) -> bool:
    print("\n⚠️  APROVAÇÃO NECESSÁRIA")
    print(f"Ferramenta: {name}")
    if arguments:
        try:
            parsed = json.loads(arguments)
            print(json.dumps(parsed, ensure_ascii=False, indent=2))
        except Exception:
            print(arguments)
    answer = input("Aprovar? [s/N]: ").strip().lower()
    return answer in {"s", "sim", "y", "yes"}


async def run_turn(agent, session, user_input: str):
    result = await Runner.run(agent, user_input, session=session)

    while result.interruptions:
        state = result.to_state()
        for interruption in result.interruptions:
            approved = _approval_prompt(interruption.name or "unknown_tool", interruption.arguments)
            if approved:
                state.approve(interruption)
            else:
                state.reject(
                    interruption,
                    rejection_message="A ação foi negada pelo usuário. Procure uma alternativa sem essa alteração.",
                )
        result = await Runner.run(agent, state, session=session)

    return result


async def main() -> None:
    ensure_runtime_dirs()
    settings = get_settings()

    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY não encontrada. Copie .env.example para .env e configure sua chave.")

    agent = build_agent()
    session = SQLiteSession(settings.session_id, str(settings.session_db))

    print("\nPERSONAL AGENT v0.1")
    print(f"Modelo: {settings.model}")
    print(f"Memória: {settings.session_db}")
    print("Digite /sair para encerrar.\n")

    while True:
        try:
            user_input = input("Você > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"/sair", "/exit", "/quit"}:
            break

        try:
            result = await run_turn(agent, session, user_input)
            print(f"\nAgente > {result.final_output}\n")
        except Exception as exc:
            print(f"\nErro > {type(exc).__name__}: {exc}\n")


if __name__ == "__main__":
    asyncio.run(main())
