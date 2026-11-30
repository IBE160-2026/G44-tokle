# Liten PR før kodefrysen: README sier at stage 3 er parkert, og den ubrukte `anthropic`-pakken er fjernet

## 2026-11-30 kl. 11:11 — Edvard Tokle

### Oppgave
Edvard ba om den lille PR-en han hadde sagt ja til tidligere samme dag («the two small things at the end, yeah do both but in their own little pr after this one merges»), nå som PR #54 (Story 6.5) er merget: README skal si at stage 3 er parkert og ikke bygget, med grunnen, og den ubrukte `anthropic`-pakken skal ut. Pakken endrer `pyproject.toml` og `uv.lock`, så PR-en må inn før kodefrysen 1. desember.

### Plan
- Hente `main` (40b7059), ny gren `freeze-readme-stage-3-and-unused-package`, første commit: Story 6.5 `done`.
- Ingen BMAD-spec: dette er ikke en story i `epics.md` og legger ikke til kode. Planen endres likevel før koden (arkitekturens Stack-tabell, PRD §6.1, begge memlogger).
- README-teksten skrives fra PRD §0 og §6.1 og beslutningsloggen 20. november, uten egne grunner.
- `uv remove anthropic`, hele testsuiten, og en oversikt til Edvard over alt annet som nevner pakken, med to veier å velge mellom.
- Vise ham alt før noe committes. AI-logg: [2026-11-30-freeze-readme-and-package.md](../../docs/ai-logs/2026-11-30-freeze-readme-and-package.md).

### Resultat
- **Edvards valg:** «1a 2 yes 3 yes, commit». (1a) bare pakken fjernes, innstillingen `ANTHROPIC_API_KEY` blir stående; (2) README-teksten som den var skrevet; (3) én setning datert 30. november i PRD §6.1, slik at README kan spores til planen.
- **Commits (lokale, ikke pushet da loggen ble skrevet):**
  - 2a2d133 `6-5-copy-windows-in-the-sample-dataset: done` (sprint-status, og CI-punktet for Story 6.5 lukket: begge kjøringene av ce31a56 hadde 9 av 9 grønne jobber, sjekket jobb for jobb)
  - 7fc9717 plan: PRD §6.1, arkitekturens Stack-tabell (raden for pakken merket «stage 3, parked: not installed», med datert notat under tabellen), begge memlogger
  - bb54bba pakken ut av `pyproject.toml` og `uv.lock` (pakken selv og 14 som bare den trengte)
  - 63e2c39 README: statusblokken øverst og en ny blokk under stage 2-lista (hva stage 3 ville gitt, hvorfor den ikke er der, hva som finnes av den)
  - 7aaf2d9 rettelse i arkitektur-memloggen (AI-en hadde talt pakkene feil)
  - 3df9a25 AI-logg
- **Sjekket:** `uv lock --check` går gjennom; pakken kan ikke lenger importeres; hele suiten 2 041 bestått, ingen feilet, ingen hoppet over (479 s), samme tall som før; etter PRD-setningen web-, ordlyd-, arkitektur- og innstillingstestene på nytt, 211 bestått. Ingenting under `src/` eller `tests/` er endret. Arkitekturtesten som nevner pakken leser kildetekst, ikke installerte pakker, og er uendret.
- **Ikke sjekket lokalt:** containeren. `docker`-jobbene i CI installerer fra den endrede låsefila og er sjekken etter push.
- **AI-feil denne økten:** overleveringsnotatet sa at stage 3 var «FR-19 til FR-22» (PRD: FR-24, README følger PRD); første memlogg-oppføring sa «15 pakker ut av installasjonen» (15 ut av låsefila medregnet pakken selv; rettet med egen oppføring); memlogg-oppføringen om at innstillingen blir stående ble skrevet før Edvard hadde valgt (ukommittert, sagt til ham; han valgte det samme).
- **Lukket i `issues.md`:** README-punktet og pakke-punktet fra 28. november, og CI-punktet for Story 6.5. 54 åpne.

### Åpne punkter
- `main` sin CI-kjøring etter mergen av PR #54 (46391113322) sto fortsatt i kø da den ble sjekket: se at den blir grønn.
- Første CI-kjøring av denne PR-en etter push: alle ni jobbene, særlig `docker`-jobbene (eneste sjekk av at bildet installerer fra den endrede `uv.lock`).
- Fra før, ikke del av denne PR-en: arkitekturen nevner fortsatt språkmodellen i Stack-tabellen og `model.py` i mappetreet, og `epics.md` og EXPERIENCE.md er ikke lest for om stage 3 høres bygget ut (står allerede i `issues.md`).
