"""Mock som teller modellkall. Brukes av kjerneflyttestene over HTTP og i nettleseren."""

from app.models.mock import MockAdapter


class Tellemodell(MockAdapter):
    """Mock som teller analyser og tekster."""

    def __init__(self) -> None:
        self.analyser_kall = 0
        self.tekst_kall = 0

    def analyser(self, grunnlag):
        self.analyser_kall += 1
        return super().analyser(grunnlag)

    def lag_tekst(self, grunnlag, analyse, svar, resultattype):
        self.tekst_kall += 1
        return super().lag_tekst(grunnlag, analyse, svar, resultattype)
