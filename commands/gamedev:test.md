# Test Sessie

Start een test sessie of voer kwaliteitschecks uit.

## Team Integratie
Als er een actief agent team draait, overweeg een QA tester teammate te spawnen:
- `name`: "qa-tester"
- Profiel: `Claude/agents/qa-tester.md`
- Geef specifieke test focus mee

Of voer als lead uit voor snelle checks.

## Wat te doen
1. Lees QA profiel: `Claude/agents/qa-tester.md`
2. Start de game als die nog niet draait
3. Gebruik **superpowers:systematic-debugging** als er specifieke bugs zijn
4. Doorloop test checklist:
   - **Functionaliteit** — Werken alle features?
   - **Visueel** — Assets correct? Z-ordering?
   - **Performance** — FPS drops? Memory?
   - **Input** — Controls responsive?
   - **Audio** — Geluid correct?
   - **Edge cases** — Grenzen testen
5. **Documenteer bevindingen** — **VERPLICHT**:
   - Bugs → `docs/todo.md` met reproductie stappen
   - Test resultaten → `docs/session-log.md`
   - Geslaagde tests ook loggen als bevestiging

## Bug Report Format (in todo.md)
```markdown
### 🐛 [Korte beschrijving]
- **Ernst:** Kritiek/Hoog/Medium/Laag
- **Stappen:**
  1. ...
  2. ...
- **Verwacht:** ...
- **Werkelijk:** ...
- **Mogelijke oorzaak:** ...
```

Argument (optioneel — test focus): $ARGUMENTS
