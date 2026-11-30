# Story 6.5: Copy-vinduer i Sample Dataset

## 2026-11-30 kl. 09:41 — Edvard Tokle

### Oppgave
Edvard ba om Story 6.5 etter at PR #53 (Story 6.4) var merget: Sample Dataset skal få de registrerte prisene som offline Copy Test trenger for de ekte lommebøkene, bygget med `build-sample` fra råfangsten, under 50 MB og uten håndredigering (FR-12, FR-18c). Siste story med kode før kodefrysen 1. desember.

### Plan
- Lese overleveringen og planen, og først måle om råfangsten faktisk dekker prisvinduene (det var aldri sjekket).
- Spec med `bmad-build`: [spec-6-5-copy-windows-in-the-sample-dataset.md](../../_bmad-output/implementation-artifacts/spec-6-5-copy-windows-in-the-sample-dataset.md), med fire spørsmål til Edvard.
- Etter svarene: plandokumentene før kode (egen commit), så bygget, opprydding i `load-sample`, tester, README, tre review-hjelpere, plantede feil, AI-logg.

### Resultat
- **Målt før noe ble planlagt** (bare antall, ingen følgertall for ekte lommebøker): fangsten har ett-minutts priser for vinduene. Offline-Scan-en priser 4 av de 10 ekte lommebøkene (minst 10 avgjorte veddemål etter Cut-off Date): 0x0f4b0a, 0x29306d, 0x736483 og 0xd3a6e5.
- **Edvards svar («1a 2a 3a 4a 5 yes 6 yes, approve and continue»), alle KI-ens anbefaling:** priser for de 4 lommebøkene appen priser (forkastet: alle 8 i offline-Scan-en); coin-flipperne får ingen senere veddemål eller prisbaner, så Random Group Check blir stående på *Not enough data* offline (forkastet: å legge dem til dagen før frysen); steady sharp får ingen prisbane; de 7 veddemålene uten pris i fangsten utelates og telles (forkastet: å hente dem nå).
- **Edvards egen sjekk før tallene ble låst:** «the wallet sitting right on the line for later bets, does it still make the pool if one of its bets ends up with no price?» Svaret er nei: 0x29306d har nøyaktig 10 senere veddemål og trenger alle 10 priset. Kjørt med appens egne funksjoner: alle 10 er priset. Egen test (`test_fr18b_the_real_wallet_on_the_line_is_in_the_pool_with_no_bet_to_spare`) og en setning i README.
- **Plan før kode:** commit 9b379c3 (epics.md Story 6.5, PRD FR-12 og FR-13, beslutningslogg, AD-14, epic-sammendrag, to memlogger). Grenens første commit, dc4f136, setter Story 6.4 til done etter PR #53.
- **Bygget:**
  - `services/scan.py`: én funksjon fra en lommeboks senere veddemål til Copy Sample (`copy_sample_of`), brukt av både Scan-en og bygget (`sample_windows`).
  - `data/real_sample.py`: bygget leser fangstens prisfil, beholder punktene inne i vinduene, leser alt tilbake gjennom `OfflineClient` og stopper hvis det ikke stemmer; `dataset.json` har Seed og fem tellinger per lommebok.
  - `__main__.py`: `build-sample` bruker alltid standard-Seed; `load-sample` glemmer lagrede `sample`-prisvinduer (`Store.drop_sample_prices`). Lukker punktet fra Story 6.2.
  - `data/offline.py`: prispunktene holdes i minnet per fil (offline-Scan 84 s uten, 68 s med; 66 s før storyen).
  - `sample_data/real/`: bygget på nytt to ganger med identiske filer. Fire lommebokfiler og `dataset.json` endret. Priser for 88 av 89, 10 av 10, 13 av 13 og 94 av 100 utvalgte veddemål, 18 536 punkter. 45,1 MB av 50.
- **Ekte offline-kjøring** (alle 1 018 Sample Wallets, kladdedatabase, sockets blokkert, 65 s): Copy Pool 6, 2 Passers i den, «Only 15 possible groups; at least 1,000 are needed.», tabellen som før (ingen ekte lommebok besto før Cut-off Date). Lest mot README linje for linje.
- **Review:** tre hjelpere, 31 funn: 26 rettet, 5 avvist med begrunnelse (logg i specen). Viktigst: README og planen sa «7 utelatt», men ved 5 minutter er det 8 (ett veddemål i 0xd3a6e5 har priser med et hull); «avgjort etter fangsten» stemte ikke for ett marked (avgjort 21. oktober, fangstens første dag); en test som ikke kunne feile og en som ikke observerte det den sa; FR-12 og FR-13 motsa seg selv.
- **Plantede feil:** 34 plantet én om gangen, 32 fanget med en gang; de to siste var feil i selve plantingen og ble fanget da de ble plantet riktig.
- **Tester:** hele suiten med `CI=true uv run pytest -rs -q`: 2 036 bestått, 0 feilet, ingen hoppet over før reviewen (2 006 før storyen). Etter review-rettelsene, på endelig kode: 2 041 bestått, 0 feilet, ingen hoppet over (478 s).
- **CI på main etter PR #53:** push-kjøringen 46258640038 var rød i «macos-latest · Python 3.12», den planlagte kjøringen på samme commit var grønn. Edvard kopierte FAILED-linjen («Tab from stop -1 went to stop 6»): tastaturtesten på Lookup-siden leste fokus før `autofocus` hadde slått inn. Rettet i testen (`tests/browser/test_checklist.py`), egen commit. Ikke gjenskapt lokalt.
- **Lukket i `issues.md`:** størrelsen før 6.5, de tomme `sample`-vinduene, coin-flipper-spørsmålet, og oppdateringen av README og offline-testen.
- AI-logg: `docs/ai-logs/2026-11-30-story-6-5.md`.
- **Edvards svar ved overleveringen («2 yes 3 yes, commit n push»):** den gamle setningen i specens låste del er rettet på hans ord (to steder, ført i Spec Change Log); `load-sample`-tilfellet fra reviewen blir stående som det er. Han fikk vite at 8, ikke 7, veddemål utelates ved 5 minutter. De to småtingene til frysen (README-setning om at steg 3 er parkert, og den ubrukte `anthropic`-pakken) skal gjøres, i en egen liten PR etter at denne er merget.
- **Commits:** koden med tester, Sample Dataset og README; tidsrettelsen for Mac-testen; planen etter review med specen; AI-loggen. Hashene står i AI-loggens del 13.

### Åpne punkter
- Sjekk alle ni CI-jobber på storyens første kjøring; `docker`-jobbene bygger bildet med større Sample Dataset og kjører offline-Scan-steget.
- Fjerde tidsavhengige test (tastaturvandringen på Lookup-siden) er rettet uten å være gjenskapt lokalt: følg macOS-jobbene.
- Egen liten PR etter merge (Edvard, 30.11): README-setning om at steg 3 er parkert, og fjerne den ubrukte `anthropic`-pakken (står fra før i `issues.md`).
