# Story 6.3: Random Group Check (flakssjekken i Copy Test)

## 2026-11-28 kl. 17:51 — Edvard Tokle

### Oppgave
Edvard ba om Story 6.3, Random Group Check, og ville høre planen før noe ble rørt. Sjekken skal si om resultatet for en følger av «Passers» kan være flaks, ved å sammenligne dem med 10 000 tilfeldige grupper fra samme Scan (FR-18b).

### Plan
- Lese planen (`epics.md` Story 6.3, PRD FR-18b) og koden, og legge fram plan og risiko før noe bygges.
- Spec med `bmad-build`: [spec-6-3-the-random-group-check.md](../../_bmad-output/implementation-artifacts/spec-6-3-the-random-group-check.md). Plandokumentene oppdatert og committet før kode (944a91d).
- Bygge sjekken i `core/copytest`, kjøre den i Copy-fasen og lagre den per Scan (skjemaversjon 10).
- De tre plantede kontrollene fra PRD-en som tester på appens egen kode, med «shared-Markets gate» målt.
- Plante feil for å se at testene oppdager dem, tre review-hjelpere, så vise alt til Edvard før commit og push.

### Resultat
- **Edvards valg før bygging («1a 2 yes»):** hvis shared-Markets-kontrollen stryker, bygges og lagres sjekken likevel, appen viser ingen Copy Verdict, og README sier hvorfor (forkastet: å bygge om sjekken før kodefrys). Offline er Copy Pool for liten; det avgjøres i Story 6.5.
- **Edvards egne krav:** feilen skal vises i en ekte test i repoet, ikke bare i KI-ens kast-simulering; og testen skal gi mening også på den korte kjøringen (100 plantede Scans).
- **Målt med appens egen kode** (`tests/test_randomgroup.py`): 10 forecaster-Passers blant 100 myntkastere: ingen tilfeldig gruppe gjorde det like bra (p = 1/10 001). Passers trukket tilfeldig: 53 av 1000 (5,3 %); 8 av de første 100. **Shared-Markets-kontrollen stryker: 301 av 1000 (30,1 %); 25 av de første 100.** Derfor er `COPY_VERDICT_SHOWN = False`; *Not enough data* sies fortsatt.
- **Bygget:** `CopyVerdict`, `CopyCheck`, `CopyTest` (`records.py`); `in_pool`, `shared_markets`, `random_group_check`, `copy_verdict`, `shown_verdict` (`core/copytest.py`); tilfeldighetsformål `randomgroup` (kode 4); tabellen `copy_check` og skjemaversjon 10 (`schema.sql`, `store.py`); Copy-fasen regner ut sjekken og antall Markets som deles av to eller flere Passers (`services/scan.py`).
- **Funnet av plantede feil og rettet:** en sjekk-rad som lageret avviser, felte hele jobben til en ny Scan i siste steg. Nå logges det, og Scan-en fullføres uten Copy Test (Edvards regel fra Story 6.2). Etter review gjelder dette bare lagerets egen avvisning (`CopyTestRefused`), ikke en låst eller full database.
- **Review:** 25 funn fra tre hjelpere: 17 rettet, 5 avvist, 3 sendt videre (ett til Edvard, ett til Story 6.4, ett var AI-loggen). Ingen fant et galt tall. Viktigst: rettingen over var for bred; de målte tallene sto bare i kommentarer (nå er 8, 25, 53 og 301 påstander i testene); Seed-testen brukte bare standard-Seed.
- **Tester:** 1919 består (1887 før), ingen hoppet over. 46 plantede feil: 45 oppdaget, 1 uten virkning. Hele `test_randomgroup.py` med 1000 kjøringer: 30 består på 2 min 36 s.
- **Ekte database:** overgangen til versjon 10 prøvd på en duplikat av den lagrede live-databasen: 61 s, alle Scan-rader like, ingen avvik mot README-tallene, sjekksummen til originalen uendret. Duplikaten er slettet. `instance/live.db` er fortsatt versjon 7. Ingen ekte wallets følgertall er lest (Story 6.6).
- **Lukket fra `issues.md`:** «Story 6.3: put the Random Group Check into the Copy phase …» og «offline, the Copy Pool is probably only 6 Wallets …» (målt: 2 Wallets, *Not enough data*).
- **Regelen for den korte testkjøringen (KI-ens forslag, Edvards ja):** 7 % som skrevet på 1000 kjøringer; under 1000 brukes linjen for «klar feil» (16 av 100), fordi 100 kjøringer ikke kan holde en 7 %-grense (de første 100 med tilfeldige Passers gir 8). De målte tallene (8, 25, 53, 301) er i tillegg påstander i testene.
- **Edvards svar ved overleveringen:** «yes to the short run rule n the logs look good, commit n push». Han hadde lest AI-loggen for denne økten og den tilbakeholdte loggen fra PRD-sjekken (0cfbdf4).
- **Commits:** 944a91d (planen før kode), 5fa1d28 (planen etter måling og review), dabdfdc (kode, tester og README), 127de4b (spec med review-logg, epic-kontekst, sprintstatus), 40df267 (AI-logg). Sammen med disse pushes 0cfbdf4 (AI-loggen fra PRD-sjekken).

### Åpne punkter
- Random Group Check tar ikke hensyn til at Passers deler Markets. Før en Copy Verdict kan vises, må sjekken endres (planendring, FR-18b og AD-20). Ikke gjort.
- Story 6.4 må planlegges ut fra at ingen Copy Verdict vises (bare *Not enough data*). Spørsmål til Edvard da: skal siden i det hele tatt vise tallet «random groups did as well in X% of draws» uten en dom, og hvor skal antall delte Markets stå som advarsel?
- Ingenting i `src/` leser den lagrede sjekken ennå (`Store.copy_check`, `copy_verdict`, `shown_verdict`). Stopper Epic 6 etter 6.3, er sjekken et lagret tall som bare testene leser; README sier det.
- En Scan som fikk følgertall av koden fra Story 6.2, mister dem ved overgangen til versjon 10 og får dem først tilbake når Copy-fasen kjøres på nytt for den (knappen kommer i Story 6.4). Gjelder ikke live-Scan-en.
- Story 6.5: avgjøre om de plantede myntkasterne offline skal få veddemål etter Cut-off Date, slik at sjekken kan trekke grupper offline (i dag: Pool på 2, *Not enough data*).
- Container-jobben i CI har ikke kjørt med skjemaversjon 10; første kjøring er ved push.
