"""Kontrollert serverlevetid for #38.

Foreløpig ingen budsjettildeling eller ekte API-transport.
"""

from collections.abc import Iterator
from contextlib import contextmanager

from app.models.budget import Budsjett, prosesslas


@contextmanager
def sperret_serverlevetid() -> Iterator[Budsjett]:
    """Hold AD-6-låsen så lenge serveren kjører."""
    with prosesslas():
        budsjett = Budsjett()

        try:
            yield budsjett
        finally:
            budsjett._steng()


def main() -> int:
    """Start Supersøker i mock-modus med prosesslåsen aktiv."""
    import uvicorn

    from app.config import Settings
    from app.main import create_app

    with sperret_serverlevetid() as budsjett:
        app = create_app(settings=Settings(mode="mock"), api_budsjett=budsjett)
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8001,
            reload=False,
            workers=1,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
