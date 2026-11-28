# Story 9.1: Kjør appen i en container (Dockerfile)

## 2026-11-28 kl. 14:44 — Edvard Tokle

### Oppgave
Edvard ba om å lese handoff, sette Story 6.2 til `done` (PR #50 var merget), og før Story 6.3 legge til en Dockerfile, slik at hvem som helst kan starte appen på samme måte på en ren maskin, med Offline Mode som standard, og at det faktisk ble testet fra bunnen av.

### Plan
- `main` hentet (merge-commit 32b9a7e), branch `dockerfile`, Story 6.2 satt til `done` (383b421).
- To valg bare Edvard kunne ta, begge AI-ens anbefaling: Docker installeres inne i WSL Ubuntu på PC-en for å kunne teste (avvist: Docker Desktop, og test bare i CI); appens kode røres ikke og beholder 127.0.0.1, med en liten videresender (socat) i containeren (avvist: et `--host`-flagg i appen).
- Prøvebygg utenfor repoet før planen ble skrevet, så planen bare lover det som er målt.
- `bmad-build`: spec [spec-9-1-run-in-a-container.md](../../_bmad-output/implementation-artifacts/spec-9-1-run-in-a-container.md). Edvards svar: «1 yes 2 yes 3 yes 4 yes, approve and continue» (spec beholdt hel, hjelpere bare til review, ny Epic 9 med én story, tre ekstra linjer i README).
- Rekkefølge i historikken: plan (a344242) før Dockerfile.

### Resultat
- **Bygget (c2cbbf7):** `Dockerfile`, `.dockerignore` (en liste over hva som får bli med), CI-jobben `docker` i `.github/workflows/tests.yml`, og README-seksjonen «Or run it in Docker». To kommandoer starter appen i Offline Mode med Sample Dataset ferdig lastet: `docker build -t liquidoracle .` og `docker run --rm -p 127.0.0.1:8044:8080 liquidoracle`. Ingenting under `src/` eller `tests/` er endret.
- **Testet fra bunnen av** (Docker Engine 29.1.3 i WSL): alle bilder og cache slettet, bygg uten cache fra en ren kopi av commiten: ca. 40 sekunder, 743 MB. 42 sjekker mot det ferdige bildet, 0 feilet, kjørt to ganger: start, sharp trader *Skilled (high confidence)*, offline Scan med Watchlist og Hold-up Test, POST fra et annet nettsted avvist (403), stopp med `docker stop` og med signalet Ctrl+C sender, annen port, live-modus (bare oppstart), data i et volum, klokke, flagg etter `run`, montert `.env`.
- **Bygget fra Windows-mappa også**, med CRLF-linjeskift, 1,5 GB lokale databaser og private notater ved siden av: ingen av dem havnet i bildet, og det samme søket finner to filer plantet med vilje.
- **Tester:** 1 887 passerer med `CI=true`, som før.
- **Review:** tre hjelpere, 34 funn. De viktigste:
  - En av de to grunnene AI-en ga Edvard for videresenderen, var feil: den lytter på alle adresser i containeren, så uten `127.0.0.1:` i kommandoen åpnes appen mot nettverket, og en annen container på samme Docker-nett nådde appen og startet en Scan (målt). Rettet i ord, ikke i kode: AD-23, beslutningsloggen, Dockerfile og README sier nå grensen.
  - Helsesjekken skrev en linje i terminalen hvert tiende sekund og ble fjernet.
  - Basebildet er låst til det som ble testet (`python:3.14.10-slim-trixie`).
  - `.env` og lokale notater holdes ute også når de ligger inne i `src/` eller `sample_data/`.
  - CI-jobben sjekker nå innholdet i bildet (med plantede filer), en offline Scan, et flagg og en annen port, og `docker stop`. AI-ens første utgave av Scan-sjekken slapp gjennom en plantet feil (coin-flipper-filene slettet); den krever nå en Scan på over 1 000 wallets.
- **Edvards avgjørelser etter review («1 keep it, 2 yes, commit n push»):** videresenderen beholdes med grensen skrevet ut; CI-jobben kjører også på GitHubs ARM-runner (det en nyere Mac bygger for).
- **Plan og dokumenter (a344242, eb58332, ef2308e):** PRD §8 og addendum, beslutningsloggen, AD-17 og AD-23, Stack-tabellen, `epics.md` (ny Epic 9 med Story 9.1, én linje i tidsreglene), to memlogger, sprint-status (6-2 `done`, 9-1 `review`). AI-logg `docs/ai-logs/2026-11-28-story-9-1.md` (273f07d).

### Åpne punkter
- CI-jobben `docker` har aldri kjørt på GitHub, og ARM-runneren (`ubuntu-24.04-arm`) kunne ikke prøves lokalt: se på første kjøring. Feiler ARM-delen der, tas den ut, og setningene om ARM i README, AD-17 og `epics.md` rettes tilbake.
- Docker Desktop på Windows og macOS er ikke prøvd (README sier det). Har noen en slik maskin før 15. desember, er de to kommandoene verdt å kjøre én gang.
- Et volum som holder en database med eldre oppsett: kommandoen README gir for å laste Sample Dataset på nytt, er bare målt på et nytt volum.
- Diagrammet under «Deployment» i arkitekturen viser fortsatt bare den første måten å starte på; containeren er beskrevet i et avsnitt under.
