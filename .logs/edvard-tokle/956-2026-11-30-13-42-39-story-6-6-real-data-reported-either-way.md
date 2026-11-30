# Story 6.6: Copy-testen på ekte data, rapportert uansett utfall

## 2026-11-30 kl. 13:42 — Edvard Tokle

### Oppgave
Edvard ba om Story 6.6 nå som den lille PR-en før frysen (PR #55) er merget: kjøre Copy-testen på den ekte skanningen fra Story 5.3 (200 lommebøker, skjæringsdato 1. juli 2025, Seed 44) og skrive resultatet inn i README uansett hvordan det ble. Storyen legger ikke til kode.

### Plan
- Hente `main` (6c7f9d4), ny gren `story-6-6-real-data-reported-either-way`, første commit: de to CI-punktene fra forrige økt lukket.
- `bmad-build`: spec med åtte spørsmål til Edvard, hvert med anbefaling. Spec: [spec-6-6-real-data-reported-either-way.md](../../_bmad-output/implementation-artifacts/spec-6-6-real-data-reported-either-way.md).
- Regelen for hva README skal rapportere, og setningen etter tallet for hvert mulig utfall, skrives og pushes før appen startes.
- Prøvekjøring først (Copy-testen på 10-lommebok-skanningen, som ikke har noen som besto), så kjører Edvard selv den som teller.
- Tallene leses fra den lagrede skanningen av et skript og sjekkes mot siden og README. Tre granskere leser README-diffen.
- AI-logg: [2026-11-30-story-6-6.md](../../docs/ai-logs/2026-11-30-story-6-6.md).

### Resultat
- **Edvards valg før kjøringen:** «1a 2 yes 3a 4 yes 5 yes 6a 7 yes 8 yes, approve and continue» (alle åtte var KI-ens anbefaling): kjøre i `instance/live.db`; prøvekjøring først; KI-en kjører prøven og han selv den som teller; rapporteringsregelen som skrevet; planen pushes før kjøring; kjøp rett før et marked stenger telles etter en regel satt på forhånd; stage 3 blir parkert; tre granskere.
- **Han strøk en setning før push:** KI-ens egen begrunnelse i beslutningsloggen («cut that last sentence, the one before it already says why. then push»). Egen commit 38645c7.
- **Commits pushet før appen ble startet:** d9a3a5c (CI-punktene), 995722c (planen med rapporteringsregelen), 38645c7 (strykningen). Pushet 12:38:33; GitHubs testkjøring for pushen (46411197858) ble opprettet 12:38:36 og er grønn. Appen ble startet første gang 12:38:46.
- **Prøvekjøringen (KI-en, skanning 1):** 546 prisforespørsler på 1 min 51 s, ingen stopp. *Not enough data*, Copy Pool 5, ingen som besto. Knappen hadde sagt «up to about 500».
- **Kjøringen som teller (Edvard, skanning 2):** 12:47:41 til 13:14:23, 26 min 42 s, én kjøring, ingen stopp, alle priser fra den gamle ettminuttsruten.
- **Resultatet slik appen lagret det:** 112 av 200 lommebøker priset; Copy Pool 110 med 7 av de 9 som besto; 16 av deres 614 markeder deles av to eller flere; snittavkastning for en følger 5 minutter etter 20,0 %; 17 av 10 000 tilfeldige grupper gjorde det minst like bra. README bruker setningen som var skrevet på forhånd for «under 5 %», uendret: under planens linje, og fortsatt ikke en dom.
- **Edvards egen sjekk da kjøringen var ferdig:** «one row says nothing priced all the way across, check why». Det er to slike rader, og begge er riktige: 0xbf5b…23ca sluttet å handle 19. juni 2025, 0x4344…caef bare solgte etter datoen (35 salg og 5 konverteringer). Det er de to som Hold-up-testen teller som «dropped».
- **Kjøp rett før stenging:** 115 av de 612 prisede veddemålene til de som besto, 1 275 av 8 180 i hele Copy Pool.
- **Gransking:** 26 funn, ingen feil tall. Rettet blant annet: «stage 2 done» sa ikke at én sjekk feiler (nå «done with one known exception»); README kommenterte enkeltrader etter at tallene var sett; Follower PnL og lommebokens egen fortjeneste er ikke like for like; reserveplanen som aldri ble bygget står nå i PRD og README. Alle 26 står i spec-ens Review Triage Log.
- **Edvards valg etter granskingen:** «1a 2a 3a 4 yes»: forklaringen av de to tomme radene blir stående; README får en begrensning om at det ikke er målt hvor langt 30,1 % gjelder når få markeder deles; knappens anslag får en README-setning, ingen kodeendring dagen før frysen; 6-6 og Epic 6 settes til `done` i denne PR-en.
- **Sjekket:** hele suiten 2 041 bestått, 4 deselected (472 s), samme tall som før; etter granskingen de tre testfilene som leser README eller Copy Test-siden, 193 bestått; `git diff main` viser ingenting under `src/`, `tests/`, `pyproject.toml`, `uv.lock`, `Dockerfile` eller `.github/`; sjekkskriptet 45 kontroller uten avvik, også mot siden etter omstart av appen.
- **Utenfor repoet:** `live-scan-200-copy-test-2026-11-30.db` med SHA-256-fil og sjekkskriptet `check_readme_copy_test.py` i datamappen; tre punkter i refleksjonsnotatene.
- **Commits etter kjøringen (Edvard: «commit n push», etter at han hadde sett oppsummeringen og commit-lista):** 5205bd9 (README), e897985 (planfilene etter kjøringen, spec, sprint-status), deretter AI-loggen og denne loggen med `issues.md`.
- **KI-feil denne økten** (AI-loggen, del 13): «meets the words of that rule» selv om én sjekk feiler; kommenterte enkeltrader mot sin egen regel; «needed 8,240 requests» (tallet er fremdriftslinjens og inkluderer prøvens lagrede priser); oppga CI-kjøringens tid som pushtid; avviste et granskerfunn på feil telling; spurte ikke Edvard straks om anslaget, slik spec-ens regel sa.
- **Lukket i `issues.md`:** åtte punkter (duplikatet for 6.6, konverteringen av `live.db` to ganger, stoppregelen for Epic 6, tidsanslaget, kjøp rett før stenging, tallene til 0x034f, PRD-ens liste over hva som er bygget). 49 åpne.

### Åpne punkter
- Knappens anslag er ikke et tak (546 mot «up to about 500»); README sier det, appens tekst er uendret.
- Det er ikke målt hvor ofte sjekken slår ut ved flaks når bare noen markeder deles (16 av 614 her); README sier at det ikke er kjent.
- PR-en må merges med vanlig merge-commit: README siterer 995722c og 38645c7.
- Refleksjonsrapporten (del 2, 30 %) gjenstår; SM-5 nevner den.
- Kjent begrensning: reserveplanen (forsikringsutvalget på 50 lommebøker) har ingen kode i appen.
