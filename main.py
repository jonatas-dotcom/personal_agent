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

from rich.console import Console  # noqa: E402
from rich.markdown import Markdown  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.syntax import Syntax  # noqa: E402

console = Console()


def _approval_prompt(name: str, arguments: str | None) -> bool:
    body = arguments or ""
    try:
        parsed = json.loads(arguments) if arguments else {}
        body = json.dumps(parsed, ensure_ascii=False, indent=2)
    except Exception:
        pass

    console.print(
        Panel(
            Syntax(body, "json", background_color="default") if body else "(sem argumentos)",
            title=f"⚠️  Aprovação necessária — {name}",
            border_style="yellow",
        )
    )
    answer = console.input(r"[bold yellow]Aprovar?[/] \[s/N]: ").strip().lower()
    return answer in {"s", "sim", "y", "yes"}


async def run_turn(agent, session, user_input: str):
    with console.status("[bold cyan]Pensando..."):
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
        with console.status("[bold cyan]Pensando..."):
            result = await Runner.run(agent, state, session=session)

    return result


async def main() -> None:
    ensure_runtime_dirs()
    settings = get_settings()

    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY não encontrada. Copie .env.example para .env e configure sua chave.")

    agent = build_agent()
    session = SQLiteSession(settings.session_id, str(settings.session_db))

    console.print(
        Panel.fit(
            f"[bold cyan]PERSONAL AGENT v0.1[/]\n"
            f"Modelo: {settings.model}\n"
            f"Memória: {settings.session_db}\n"
            f"[dim]Digite /sair para encerrar.[/]",
            border_style="cyan",
        )
    )

    while True:
        try:
            user_input = console.input("[bold green]Você[/] > ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Encerrando.[/]")
            break

        if not user_input:
            continue
        if user_input.lower() in {"/sair", "/exit", "/quit"}:
            break

        try:
            result = await run_turn(agent, session, user_input)
            console.print(Panel(Markdown(result.final_output), title="Agente", border_style="cyan"))
        except Exception as exc:
            console.print(Panel(f"{type(exc).__name__}: {exc}", title="Erro", border_style="red"))


if __name__ == "__main__":
    asyncio.run(main())
