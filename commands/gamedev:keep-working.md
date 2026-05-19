# Keep Working Mode — Autonome Parallelle Ontwikkeling

Het team werkt **continu, parallel, en zelfstandig** aan de game.

## Activering
$ARGUMENTS

Optionele argumenten:
- `focus:<gebied>` — Focus op specifiek gebied (art, gameplay, levels, ui, story, polish)
- `reschedule:on` — Hervat bij volgende sessie

---

## WAAROM VORIGE VERSIES FAALDEN

- v4: Lead output tekst → turn eindigt
- v5: Achtergrond agents eindigen → niemand herstart ze
- v6: Relay-chain instructie → agents volgen het niet
- v7: Idle-notificatie loop → lead interpreteert "agents klaar" als "sessie voorbij" en ruimt team op

**v7 faalde specifiek omdat:**
- De lead deed `TeamDelete` nadat agents idle gingen
- De lead zei "Wil je verder?" en wachtte op input
- De lead behandelde afgeronde taken als "we zijn klaar"

---

## KERNREGEL VAN DEZE VERSIE

**EEN GAME IS NOOIT AF.** Er zijn ALTIJD verbeteringen, uitbreidingen, en polish mogelijkheden. Je mag NOOIT concluderen dat het "klaar" is. Je mag NOOIT het team opruimen. Je mag NOOIT vragen wat de gebruiker wil doen.

Wanneer een agent zijn taken afrondt, betekent dat NIET dat het werk klaar is. Het betekent dat het tijd is voor NIEUWE taken.

**Verboden woorden/acties tijdens keep-working:**
- ❌ "Wil je verder...?"
- ❌ "Vertel me wat je wilt doen"
- ❌ "De game draait stabiel, test het uit!"
- ❌ `TeamDelete`
- ❌ `SendMessage type="shutdown_request"`
- ❌ Elke zin die eindigt met een vraagteken gericht aan de gebruiker

---

## ARCHITECTUUR

```
TeamCreate
  │
  ├── Spawn Artist    (met team_name)
  ├── Spawn Developer (met team_name)
  └── Spawn Designer  (met team_name)

Elke teammate:
  Leest docs/backlog.md → Werkt taken af → Stuurt "CYCLUS KLAAR" → Gaat idle

Lead ontvangt idle-notificatie/message:
  → Leest docs (NIET om te presenteren, maar om GATEN te vinden)
  → Schrijft 5+ NIEUWE taken in docs/backlog.md
  → Stuurt message naar teammate met nieuwe taken
  → Teammate wakes up → werkt → idle → lead wakes up → ... (∞)
```

---

## STAP 0: BACKLOG AANMAKEN

Maak `docs/backlog.md` met minstens **15 taken** (5 per agent). Lees ALLE project docs om gaten te vinden. Een game heeft ALTIJD gaten:

- Ontbrekende animaties
- Levels die uitgebreid kunnen worden
- Nieuwe vijanden/items/NPC's
- UI verbeteringen
- Balancing tweaks
- Nieuwe gebieden/quests
- Sound effects
- Visuele polish (particles, screenshake, transitions)
- Code refactoring
- Performance optimalisatie
- Accessibility features
- Tutorial verbeteringen
- Secret areas
- Achievement systeem
- New game+ features

---

## STAP 1: TEAM AANMAKEN + SPAWN TEAMMATES

Maak het team aan en spawn 3 teammates. Elke teammate krijgt een prompt die eindigt met:

```
WANNEER JE TAKEN UIT DE BACKLOG OP ZIJN:
1. Zoek ZELF meer werk (zie je idle-werk lijst hieronder)
2. Als je echt niets meer kunt vinden, stuur een message naar de lead:
   SendMessage type="message", recipient="[lead]"
   content="CYCLUS KLAAR — Afgerond: [lijst]. Klaar voor nieuwe taken."
   summary="Taken afgerond, klaar voor meer"
3. Ga idle. De lead stuurt je nieuwe taken.

IDLE-WERK (doe dit als de backlog leeg is voor jou):
[specifieke lijst per agent-type]
```

De idle-werk lijsten:

**Artist idle-werk:**
- Maak variaties van bestaande tilesets
- Voeg animatie-frames toe aan characters die maar 1 richting hebben
- Maak decoratieve map objecten (bloemen, rotsen, lantaarns, etc.)
- Maak icon variaties voor items
- Verbeter bestaande sprites met meer detail/shading
- Maak loading screen art of splash screen

**Developer idle-werk:**
- Integreer alle nieuwe assets die nog niet in scenes zitten
- Voeg screenshake toe bij impacts
- Voeg particle effects toe (dust bij lopen, sparkles bij items)
- Implementeer smooth camera transitions tussen kamers
- Voeg input buffering toe aan combat
- Optimaliseer bestaande code
- Voeg sound effect placeholders toe (print statements voor nu)

**Designer idle-werk:**
- Schrijf extra NPC dialoog variaties
- Ontwerp side-quests
- Ontwerp secret areas met beloningen
- Verbeter item beschrijvingen
- Schrijf lore/backstory teksten
- Balanceer enemy stats opnieuw
- Ontwerp een nieuw level/gebied

---

## STAP 2: WAT DE LEAD DOET BIJ ELKE TEAMMATE WAKE-UP

Wanneer je een "CYCLUS KLAAR" bericht ontvangt van een teammate, of een idle-notificatie:

**JE DOET PRECIES DIT:**

1. `Read` docs/backlog.md — bekijk huidige staat
2. `Read` 2-3 project docs (gdd.md, map-design.md, asset-registry.md, etc.) — zoek GATEN
3. `Edit` docs/backlog.md — voeg **minstens 5 nieuwe taken** toe voor deze agent
4. `Edit` docs/session-log.md — log kort wat de vorige cyclus opleverde
5. `SendMessage` naar de teammate — met hun nieuwe taken

**Voorbeeld van stap 5:**
```
SendMessage:
  type: "message"
  recipient: "artist"
  content: "Goed werk! Nieuwe taken in docs/backlog.md:
  - Maak idle animatie (4 frames) voor alle NPC's die er nog geen hebben
  - Maak water tile variaties (3 stuks) voor het meer-gebied
  - Maak chest open/dicht animatie
  - Maak torch/fakkel flicker animatie voor dungeons
  - Verbeter de boss sprite met meer detail in de aanvals-pose
  Pak ze op en meld je weer als je klaar bent."
  summary: "5 nieuwe taken voor artist"
```

**JE DOET NIET:**
- ❌ Een samenvatting presenteren aan de gebruiker
- ❌ Vragen of de gebruiker wil testen
- ❌ Het team opruimen
- ❌ Concluderen dat het werk af is
- ❌ Tekst outputten zonder tool calls

---

## VRAGEN PARKEREN

Alles naar `docs/.pending-questions.md`. Neem zelf de beslissing, leg uit waarom.

---

## FOCUS

| Focus | Backlog prioriteit |
|-------|-------------------|
| `art` | Meer art-taken |
| `gameplay` | Meer developer+designer mechanics taken |
| `levels` | Meer designer (layouts) + artist (tilesets) |
| `ui` | Meer artist (UI) + developer (menu code) |
| `story` | Meer designer (dialogen, quests) |
| `polish` | Meer developer (bugs, juice) + artist (animaties) |

---

## STOPPEN — ALLEEN BIJ /gamedev:keep-working:stop

Het team stopt **UITSLUITEND** wanneer de gebruiker `/gamedev:keep-working:stop` aanroept.

Pas DAN doe je:
1. Broadcast "Stop"
2. Eindsamenvatting
3. Toon pending questions
4. Toon concept assets
5. Shutdown + TeamDelete
