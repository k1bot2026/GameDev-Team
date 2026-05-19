# Documentatie Regels — VERPLICHT voor ALLE Agents

Elke agent/teammate in het GameDev team MOET deze regels volgen.

## Sessie Log (`docs/session-log.md`)

Na ELKE significante actie, voeg een entry toe:

```markdown
### [YYYY-MM-DD HH:MM] — [Korte beschrijving]
- **Wat:** [Wat is er veranderd/gemaakt]
- **Waarom:** [Reden — gebruikersinstructie, bug fix, design beslissing]
- **Door:** [Agent rol — Artist/Developer/Designer/QA/Lead]
- **Bestanden:** [Lijst van gewijzigde/nieuwe bestanden]
- **Status:** [Werkt / Bug / Needs Review / Goedgekeurd]
```

### Wat telt als "significante actie"?
- Nieuwe code geschreven of bestaande aangepast
- Nieuwe asset gemaakt of bestaande gewijzigd
- Design beslissing genomen
- Bug gevonden of gefixt
- Game gestart/gestopt/gecrasht
- Feature afgerond of milestone bereikt

## Game Design Document (`docs/gdd.md`)

Update bij:
- Nieuwe mechanic toegevoegd of gewijzigd
- Balancing waarden aangepast
- Vijand/item/level ontwerp veranderd
- Scope wijziging

Voeg een changelog entry toe onderaan:
```markdown
## Changelog
- [YYYY-MM-DD] [Beschrijving van wijziging] — [Reden]
```

## Art Style Guide (`docs/art-style-guide.md`)

Update bij:
- Palette wijziging
- Nieuwe stijlregel ontdekt of besloten
- Outline/shading stijl aangepast
- Nieuwe referenties toegevoegd

## Asset Catalog (`docs/asset-catalog.md`)

Update bij ELKE asset actie:
- Nieuwe asset → rij toevoegen met status ⏳ Todo of 📝 Concept
- Review feedback → status naar 🔄 Review, versie ophogen
- Goedkeuring → status naar ✅ Final
- Bestands- of locatiewijziging → pad updaten

## Todo & Bugs (`docs/todo.md`)

- Nieuwe taak ontdekt → direct toevoegen
- Bug gevonden → direct loggen met reproductie stappen en ernst
- Taak afgerond → afvinken met datum
- Bug gefixt → afvinken, noteer de fix

## Sessie Samenvatting

Aan het EIND van elke sessie (of bij shutdown) een samenvatting schrijven:

```markdown
---
## Sessie Samenvatting — [datum]
- **Belangrijkste wijzigingen:** [bullets]
- **Design beslissingen:** [bullets]
- **Open punten:** [bullets]
- **Volgende stappen:** [bullets]
```

## Gouden Regel

> **Als het niet gedocumenteerd is, is het niet gebeurd.**

Documentatie is geen extra taak — het IS onderdeel van elke taak.
