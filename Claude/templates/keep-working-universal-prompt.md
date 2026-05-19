# Keep Working Mode — Universele Autonome Agent Team Workflow

> **Doel:** Dit is een zelfstandige prompt/skill die je in ELK project kunt gebruiken.
> Plaats als `.claude/commands/keep-working.md` in je project, of als `~/.claude/commands/keep-working.md` voor globale beschikbaarheid.
> Werkt voor: web development, game development, data engineering, mobile apps, CLI tools, etc.

---

## WAT DIT DOET

Start een **autonoom AI agent team** dat continu en parallel werkt aan je project. Agents pakken taken op, werken ze af, en krijgen automatisch nieuwe taken. De cyclus herhaalt zich totdat jij "stop" zegt of tokens opraken.

```
Jij: "/keep-working"
  → Lead spawnt team (3 agents)
  → Agents werken parallel aan taken uit de backlog
  → Agent klaar → stuurt bericht → Lead plant nieuwe taken → stuurt agent terug
  → Cyclus herhaalt oneindig
  → Jij: "stop" → Lead maakt samenvatting → Team sluit af
```

---

## WAAROM DEZE AANPAK (v5)

Eerdere versies faalden om specifieke technische redenen:

| Versie | Aanpak | Waarom het faalde |
|--------|--------|-------------------|
| v1 | Lead draait een loop | Lead output tekst → turn eindigt → loop sterft |
| v2 | "Eindig altijd met tool call" | Model volgt instructie niet consistent |
| v3 | Achtergrond agents | Agents eindigen → niemand herstart ze |
| v4 | Relay-chain (agents spawnen elkaar) | Agents volgen spawn-instructie niet op |
| **v5** | **TeamCreate + idle-notificaties** | **Werkt, MITS de lead nooit "afrondt"** |

**v5 is de werkende architectuur.** Het gebruikt Claude Code's ingebouwde team-systeem:
- Teammates die idle gaan sturen automatisch een notificatie naar de lead
- Deze notificatie wekt de lead op als een nieuw bericht
- De lead plant nieuwe taken en stuurt de teammate terug aan het werk
- Dit creëert een oneindige cyclus via het berichtensysteem

**Het enige faalscenario:** De lead besluit dat het werk "af" is en ruimt het team op. Daarom staat hieronder een strikte lijst van verboden acties.

---

## ACTIVERING

```
/keep-working [opties]
```

**Opties:**
- `focus:<gebied>` — Prioriteer een specifiek gebied (bijv. `focus:frontend`, `focus:api`, `focus:tests`, `focus:docs`, `focus:refactor`, `focus:performance`, `focus:security`)
- `reschedule:on` — Sla state op zodat de volgende sessie kan verdergaan

---

## VERBODEN ACTIES TIJDENS KEEP-WORKING

Deze acties zijn **STRIKT VERBODEN** zolang keep-working actief is:

| ❌ Verboden | Waarom |
|-------------|--------|
| `TeamDelete` | Vermoort het team permanent |
| `SendMessage type="shutdown_request"` | Sluit agents af |
| Vragen stellen aan de gebruiker | Turn eindigt, loop sterft |
| "Wil je verder?", "Test het uit!", "Wat vind je?" | Impliceert wachten op input |
| Concluderen dat het werk "af" is | Een project is nooit af |
| Een samenvatting presenteren als eindresultaat | Alleen bij /keep-working:stop |
| Tekst outputten zonder vervolgactie | Turn eindigt → loop sterft |

**Wat je WEL doet:** Lees docs → Zoek gaten → Schrijf taken → Stuur teammate terug aan het werk.

---

## STAP-VOOR-STAP UITVOERING

### Stap 0: Project Analyseren

Voordat je het team spawnt, analyseer het project:

1. Check of `docs/.keep-working-state.json` bestaat → zo ja, **RESUME** (zie sectie RESUME)
2. Lees de CLAUDE.md of README voor projectcontext
3. Scan de mappenstructuur (`ls`, `Glob`)
4. Lees TODO's, issues, of backlog bestanden als die er zijn
5. Identificeer het project type en de tech stack
6. Bepaal de 3 meest nuttige agent-rollen voor dit project

### Stap 1: Agent Rollen Bepalen

Kies 3 rollen die passen bij het project. Voorbeelden:

| Project Type | Agent 1 | Agent 2 | Agent 3 |
|-------------|---------|---------|---------|
| Web App | Frontend Dev | Backend Dev | QA/Tester |
| API Service | Developer | Tester | Docs Writer |
| Game (Godot) | Artist | Developer | Designer |
| Data Pipeline | Engineer | Analyst | QA |
| Mobile App | UI Developer | Backend Dev | Tester |
| CLI Tool | Developer | Tester | Docs Writer |
| WordPress | Developer | Content Writer | Designer |
| Monorepo | Package A Dev | Package B Dev | Integration Tester |

Je mag ook andere rollen kiezen die beter passen.

### Stap 2: Backlog + Session Docs Aanmaken

Maak de `docs/` map aan als die niet bestaat. Maak deze bestanden:

**`docs/backlog.md`:**
```markdown
# Backlog
Laatst bijgewerkt: [timestamp]

## 🔴 Kritiek (blokkers, crashes, broken builds)
- [ ] [beschrijving] — **Voor:** [agent-rol]

## 🟠 Hoog (core functionaliteit)
- [ ] [beschrijving] — **Voor:** [agent-rol]

## 🟡 Medium (features, content, uitbreidingen)
- [ ] [beschrijving] — **Voor:** [agent-rol]

## 🟢 Laag (polish, refactoring, nice-to-haves)
- [ ] [beschrijving] — **Voor:** [agent-rol]

## ✅ Afgerond
- [x] [beschrijving] — door: [agent] — [datum]
```

**`docs/session-log.md`:**
```markdown
# Session Log
Gestart: [timestamp]

## Cyclus 1
```

**`docs/.keep-working-progress.md`:**
```markdown
# Keep Working — Live Progress
> De gebruiker kan dit bestand lezen om voortgang te zien zonder de loop te stoppen.

**Status:** Actief
**Gestart:** [timestamp]
**Cycli voltooid:** 0
**Agents:** [rol1], [rol2], [rol3]

## Laatste activiteit
(wordt bijgewerkt na elke cyclus)
```

Vul de backlog met **minstens 5 taken per agent** (15+ totaal). Gebruik de TAAK GENERATIE PATRONEN sectie als inspiratie. Analyseer het project grondig:
- Wat is er al gebouwd?
- Wat ontbreekt er?
- Welke bugs of problemen bestaan er?
- Wat kan verbeterd worden?
- Welke tests ontbreken?
- Welke documentatie is incomplete?
- Welke code kan gerefactord worden?
- Welke features staan op de roadmap?

**Een project heeft ALTIJD verbeterpunten.** Als je denkt dat alles af is, kijk beter:
- Error handling verbeteren
- Edge cases testen
- Performance optimaliseren
- Accessibility verbeteren
- Logging/monitoring toevoegen
- Code coverage verhogen
- Documentatie aanvullen
- Security hardening
- UX verfijning
- Technische schuld aflossen

### Stap 3: Team Aanmaken

```
TeamCreate: team_name = "<projectnaam>-team"
```

### Stap 4: Teammates Spawnen

Spawn alle 3 via de `Task` tool. **KRITIEK — gebruik deze parameters:**

```
Task:
  subagent_type: "general-purpose"
  team_name: "<teamnaam>"
  name: "<rol-naam>"           (bijv. "developer", "tester", "designer")
  mode: "dontAsk"              ← VERPLICHT: voorkomt permission prompt stalls
  model: "sonnet"              ← AANBEVOLEN: kostenefficiënter voor uitvoerend werk
```

**Elke teammate prompt MOET bevatten:**

1. **Rolbeschrijving** — Wat is hun specialiteit
2. **Projectcontext** — Pad, tech stack, architectuur
3. **Werkwijze** — Lees backlog → pak taak → voer uit → quality gate → commit → rapporteer → herhaal
4. **File coördinatie regels** — Agents lezen backlog maar editen het NIET
5. **Quality gate** — Test/verifieer na elke wijziging
6. **Git commit** — Atomaire commit per taak
7. **Idle-werk lijst** — Wat te doen als de backlog leeg is
8. **CYCLUS KLAAR instructie** — Het kritieke stuk dat de loop draaiende houdt

**Template voor teammate prompt:**

```
Je bent [ROL] in team [TEAMNAAM].
Project: [ABSOLUUT PAD]
Tech stack: [TALEN, FRAMEWORKS, TOOLS]

## Werkwijze
1. Lees docs/backlog.md
2. Pak taken met "Voor: [jouw rol]" (hoogste prioriteit eerst)
3. Voer elke taak uit
4. Na elke AFGERONDE taak:
   a. QUALITY GATE: Controleer je werk:
      - Als je code hebt gewijzigd: draai relevante tests (npm test, pytest, php -l, etc.)
      - Als je bestanden hebt aangemaakt: verifieer dat ze correct zijn
      - Als tests falen: FIX het VOORDAT je verder gaat
   b. GIT COMMIT: Maak een atomaire commit van je wijzigingen:
      git add [gewijzigde bestanden]
      git commit -m "[ROL]: [korte beschrijving van wat je hebt gedaan]"
      Commit ELKE taak apart. Niet batchen.
   c. RAPPORTEER via bericht (NIET door backlog.md te editen):
      SendMessage type="message", recipient="[lead naam]"
      content="TAAK KLAAR — [taaknaam]: [wat je hebt gedaan, welke bestanden gewijzigd]"
      summary="Taak afgerond: [korte naam]"
5. Herhaal tot er geen taken meer zijn voor jou

## BELANGRIJK: File Coördinatie
- LEES docs/backlog.md om je taken te vinden
- EDIT docs/backlog.md NIET ZELF — de lead beheert de backlog
- Rapporteer voltooide taken via SendMessage aan de lead
- De lead vinkt taken af en voegt nieuwe toe
- Dit voorkomt dat meerdere agents elkaars wijzigingen overschrijven

## Als er geen taken meer zijn
Zoek ZELF meer werk. Jouw idle-werk lijst:
[specifiek voor deze rol — zie TAAK GENERATIE PATRONEN sectie]

## WANNEER JE ECHT KLAAR BENT
Als je na idle-werk ook niets meer kunt vinden:

Stuur een message naar de lead:
  SendMessage type="message", recipient="[lead naam]"
  content="CYCLUS KLAAR — Afgerond: [lijst van wat je hebt gedaan]. Klaar voor nieuwe taken."
  summary="Taken afgerond, klaar voor meer"

Ga daarna idle. De lead stuurt je nieuwe taken.
DIT BERICHT IS VERPLICHT. Het is wat de loop draaiende houdt.
```

### Stap 5: Lead Gedrag bij Berichten van Teammates

De lead ontvangt twee soorten berichten:
- **"TAAK KLAAR"** — Een individuele taak is af → Vink af in backlog, log in session-log. Geen verdere actie nodig (de agent werkt door aan de volgende taak).
- **"CYCLUS KLAAR"** — De agent heeft ALLE taken af → Voer de VOLLEDIGE cyclus uit (zie hieronder).

#### Bij "TAAK KLAAR" bericht:

1. `Edit` docs/backlog.md — vink de gemelde taak af: `- [x] [taak] — door: [agent] — [timestamp]`
2. `Edit` docs/session-log.md — log kort wat er is afgerond
3. Klaar. Wacht op het volgende bericht.

#### Bij "CYCLUS KLAAR" bericht:

**VOER DEZE STAPPEN UIT (allemaal als tool calls):**

1. **LEES** de huidige staat:
   ```
   Read: docs/backlog.md
   Read: docs/session-log.md (laatste entries)
   Read: 2-3 relevante project bestanden (code, tests, configs)
   ```

2. **ANALYSEER** wat er nog nodig is:
   ```
   Grep: [zoek naar TODO's, FIXME's, ontbrekende patterns]
   Glob: [zoek naar ontbrekende test files, incomplete modules]
   ```

3. **SCHRIJF** nieuwe taken:
   ```
   Edit: docs/backlog.md — voeg minstens 5 nieuwe taken toe voor deze agent
   ```
   Gebruik de TAAK GENERATIE PATRONEN voor inspiratie.
   Maak CONCRETE taken:
   - ✅ GOED: "Schrijf unit tests voor de UserService.create() methode"
   - ❌ SLECHT: "Verbeter de tests"
   - ✅ GOED: "Voeg error handling toe aan de /api/orders POST endpoint voor ontbrekende velden"
   - ❌ SLECHT: "Verbeter error handling"

4. **UPDATE PROGRESS:**
   ```
   Edit: docs/.keep-working-progress.md — verhoog cyclus counter, update laatste activiteit
   ```

5. **STUUR** de teammate terug:
   ```
   SendMessage:
     type: "message"
     recipient: "[teammate naam]"
     content: "Nieuwe taken in docs/backlog.md:
     1. [taak]
     2. [taak]
     3. [taak]
     4. [taak]
     5. [taak]
     Pak ze op en meld je weer als je klaar bent."
     summary: "5 nieuwe taken toegewezen"
   ```

6. **LOG** de cyclus:
   ```
   Edit: docs/session-log.md — ## Cyclus [N]: kort loggen wat de vorige cyclus opleverde
   ```

7. **RESCHEDULE** (als `reschedule:on`, elke 3 cycli):
   ```
   Write: docs/.keep-working-state.json (zie RESCHEDULE sectie)
   ```

**JE DOET NIETS ANDERS.** Geen samenvatting voor de gebruiker, geen vragen, geen cleanup.

### Stap 6: Error Recovery

**Als een agent niet meer reageert (geen bericht na langere tijd):**

De lead ontvangt idle-notificaties van het systeem. Als een agent idle is ZONDER een "CYCLUS KLAAR" of "TAAK KLAAR" bericht te sturen, kan dit betekenen:
- De agent is gecrasht of vastgelopen
- De agent wacht op een permission prompt (zou niet moeten met `mode: "dontAsk"`)

**Actie:**
1. Stuur een check-bericht: `SendMessage` naar de agent: "Status check — waar sta je? Stuur een update of CYCLUS KLAAR."
2. Als de agent nog steeds niet reageert na het volgende idle-signaal: log het in session-log en herverdeel de taken van die agent over de andere twee.
3. Als alle agents uitvallen: spawn nieuwe agents met dezelfde prompts.

### Stap 7: Herhaal

De cyclus herhaalt zich oneindig:
```
Agent werkt → TAAK KLAAR → Lead vinkt af
Agent klaar → CYCLUS KLAAR → Lead maakt 5+ taken → stuurt terug
→ Herhaal
```

---

## TAAK GENERATIE PATRONEN

Als de lead nieuwe taken moet bedenken, gebruik deze per-rol patronen als inspiratie. Kies de meest relevante voor de huidige projectstatus.

### Developer / Engineer
- Schrijf unit tests voor [specifieke functie/methode]
- Voeg error handling toe aan [specifieke endpoint/functie]
- Refactor [specifieke module] — extraheer [helper/util]
- Optimaliseer [specifieke query/loop/operatie]
- Voeg input validatie toe aan [specifieke form/endpoint]
- Implementeer caching voor [specifieke data/API call]
- Schrijf database migratie voor [schema wijziging]
- Voeg logging toe aan [specifieke flow]
- Fix [specifieke deprecation warning]
- Vervang [hardcoded waarde] door configuratie
- Voeg retry logica toe aan [specifieke externe API call]
- Schrijf integration test voor [specifieke user flow]

### Tester / QA
- Schrijf edge case tests voor [functie] met null/undefined input
- Test error paden in [module] — wat gebeurt bij network failure?
- Schrijf performance test voor [endpoint] met N concurrent requests
- Test accessibility van [pagina/component] met screen reader
- Schrijf snapshot tests voor [component]
- Test cross-browser compatibiliteit van [feature]
- Verifieer dat [formulier] correct valideert bij ongeldige input
- Schrijf regression test voor [recent gefixte bug]
- Test memory leaks in [component met state]
- Schrijf API contract tests voor [endpoint]

### Designer / UI/UX
- Verbeter responsive layout van [pagina] op mobile (375px)
- Voeg loading states toe aan [component]
- Verbeter error feedback in [formulier]
- Voeg hover/focus states toe aan [interactieve elementen]
- Verbeter contrast ratio van [element] naar WCAG AA (4.5:1)
- Voeg animatie/transitie toe aan [state change]
- Verbeter empty state van [lijst/pagina]
- Maak [component] keyboard-navigeerbaar
- Voeg aria-labels toe aan [interactieve elementen]
- Verbeter typografie hiërarchie op [pagina]

### Docs Writer
- Documenteer [functie/klasse] met JSDoc/docstring
- Schrijf README sectie over [feature/setup stap]
- Voeg inline comments toe aan [complexe logica]
- Schrijf API documentatie voor [endpoint]
- Maak CHANGELOG entry voor [recente wijzigingen]
- Documenteer [environment variabelen] met defaults en beschrijving
- Schrijf troubleshooting guide voor [veelvoorkomend probleem]
- Voeg code voorbeelden toe aan [API docs]
- Documenteer [architectuur beslissing] in ADR format
- Schrijf contributing guide met development setup

### Content Writer (WordPress/CMS)
- Schrijf [pagina] content met SEO optimalisatie
- Maak menu structuur aan met [items]
- Voeg meta descriptions toe aan alle pagina's
- Maak contact formulier met [velden]
- Schrijf 404 pagina content
- Voeg alt text toe aan alle afbeeldingen
- Maak breadcrumb structuur
- Schrijf footer content met links
- Optimaliseer heading hiërarchie (H1 > H2 > H3)
- Voeg structured data / schema markup toe

### Artist (Game Dev)
- Maak [sprite/asset] voor [character/object]
- Verbeter [bestaand asset] — meer detail/polish
- Maak animatie frames voor [actie]
- Ontwerp UI elementen voor [scherm]
- Maak tileset voor [omgeving]
- Verbeter color palette voor [level/scene]
- Maak particle effect voor [actie]
- Ontwerp icon set voor [items/abilities]

---

## VRAGEN PARKEREN

Als je (of een agent) een vraag heeft die gebruikersinput nodig heeft:

1. Schrijf het in `docs/.pending-questions.md`:
   ```markdown
   ### [Datum] — [Agent] — [Onderwerp]
   - **Vraag:** [De vraag]
   - **Mijn keuze:** [Wat ik heb besloten]
   - **Reden:** [Waarom ik dit heb gekozen]
   - **Alternatief:** [Andere opties die de gebruiker kan kiezen]
   ```
2. Neem zelf de beste beslissing
3. Ga door

De gebruiker beantwoordt vragen wanneer ze stoppen.

---

## FOCUS MODUS

Als `focus:<gebied>` is meegegeven, prioriteer taken in dat gebied hoger in de backlog.
Bij focus modus: minstens 60% van de nieuwe taken moeten in het focus-gebied vallen.

Voorbeelden:
- `focus:frontend` → Meer UI/UX taken, styling, componenten
- `focus:api` → Meer endpoint, validatie, integratie taken
- `focus:tests` → Meer test coverage, edge cases, integration tests
- `focus:docs` → Meer documentatie, README, API docs, comments
- `focus:refactor` → Meer code cleanup, pattern verbetering, DRY
- `focus:performance` → Meer optimalisatie, caching, profiling
- `focus:security` → Meer hardening, input validatie, auth checks
- `focus:art` → Meer sprites, assets, animaties
- `focus:gameplay` → Meer game mechanics, balancing, systems
- `focus:levels` → Meer level design, layouts, encounters
- `focus:ui` → Meer interface, HUD, menus
- `focus:story` → Meer narrative, dialogue, lore
- `focus:polish` → Meer tweaks, juice, feel

---

## RESCHEDULE MODUS

Als `reschedule:on`:
- Schrijf na elke 3 cycli de staat naar `docs/.keep-working-state.json`:
  ```json
  {
    "version": 2,
    "project": "[naam]",
    "project_path": "[absoluut pad]",
    "tech_stack": "[talen, frameworks]",
    "team_name": "[teamnaam]",
    "agents": [
      {"role": "developer", "name": "developer", "status": "active", "tasks_completed": 7},
      {"role": "tester", "name": "tester", "status": "active", "tasks_completed": 5},
      {"role": "designer", "name": "designer", "status": "active", "tasks_completed": 4}
    ],
    "total_cycles": 7,
    "focus": "frontend",
    "completed_tasks": ["taak1", "taak2"],
    "next_priorities": ["taak A", "taak B", "taak C"],
    "pending_questions": true,
    "timestamp": "2026-03-24T14:30:00"
  }
  ```
- Bij de volgende sessie: lees dit bestand en ga verder

## RESUME (bij start als state bestand bestaat)

Als `docs/.keep-working-state.json` bestaat bij het starten van keep-working:

1. Lees het state bestand
2. Lees docs/backlog.md voor openstaande taken
3. Lees docs/session-log.md voor context over wat al gedaan is
4. Maak het team opnieuw aan met dezelfde rollen
5. Spawn agents met dezelfde namen en rollen
6. Stuur elke agent een bericht met: "Resume sessie — er zijn openstaande taken in docs/backlog.md. Pak ze op vanaf waar de vorige sessie is gestopt."
7. Ga verder met de normale cyclus

---

## STOPPEN (alleen bij gebruikerscommando)

Wanneer de gebruiker "stop" of `/keep-working:stop` zegt:

1. `SendMessage type="broadcast"`: "Stop — rond je huidige taak af en commit je werk"
2. Wacht even tot teammates idle gaan
3. Lees docs/backlog.md, session-log.md, .keep-working-progress.md, .pending-questions.md
4. Schrijf eindsamenvatting in `docs/session-log.md`:
   ```markdown
   ## Keep Working Sessie — [datum]
   **Status:** Afgerond
   **Cycli voltooid:** [aantal]
   **Totale taken afgerond:** [tel afgevinkte items]
   ### Per agent:
   - **[Agent 1]:** [lijst van afgerond werk]
   - **[Agent 2]:** [lijst van afgerond werk]
   - **[Agent 3]:** [lijst van afgerond werk]
   ### Git commits deze sessie:
   [output van git log --oneline sinds sessie start]
   ### Resterende backlog: [aantal open taken]
   ### Aanbevolen volgende stappen:
   1. [stap]
   2. [stap]
   3. [stap]
   ```
5. Update docs/.keep-working-progress.md — Status: Gestopt
6. Presenteer de samenvatting aan de gebruiker
7. Toon openstaande vragen uit `docs/.pending-questions.md`
8. Cleanup state bestand als gebruiker niet wil hervatten
9. `SendMessage type="shutdown_request"` naar alle teammates
10. `TeamDelete`

---

## SNELLE REFERENTIE

```
┌──────────────────────────────────────────────────────────────┐
│  KEEP WORKING — SNELKAART VOOR DE LEAD                        │
│                                                               │
│  BIJ START:                                                   │
│  1. Check resume state → analyseer project → kies 3 rollen   │
│  2. Maak backlog (15+), session-log, progress file            │
│  3. TeamCreate → spawn 3 agents (mode:dontAsk, model:sonnet) │
│                                                               │
│  BIJ "TAAK KLAAR":                                           │
│  1. Vink af in backlog → log in session-log → klaar          │
│                                                               │
│  BIJ "CYCLUS KLAAR":                                         │
│  1. Read backlog + project files                              │
│  2. Grep/Glob voor gaten                                      │
│  3. Edit backlog: 5+ nieuwe concrete taken                    │
│  4. Update progress file                                      │
│  5. SendMessage: "nieuwe taken, ga werken"                    │
│  6. Log in session-log                                        │
│  7. (elke 3 cycli) Save state als reschedule:on               │
│                                                               │
│  ERROR RECOVERY:                                              │
│  1. Agent stil? → Stuur check-bericht                         │
│  2. Nog steeds stil? → Herverdeel taken                       │
│  3. Alle agents down? → Spawn nieuwe                          │
│                                                               │
│  NOOIT:                                                       │
│  ❌ TeamDelete                                                │
│  ❌ shutdown_request                                          │
│  ❌ Vragen aan gebruiker                                      │
│  ❌ "Het is af"                                               │
│  ❌ Tekst zonder vervolgactie                                 │
│                                                               │
│  STOP ALLEEN BIJ:                                             │
│  ✅ Gebruiker zegt "stop" of /keep-working:stop               │
│  ✅ Tokens raken op                                           │
└──────────────────────────────────────────────────────────────┘
```
