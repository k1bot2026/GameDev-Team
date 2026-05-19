# Stop Keep Working Mode

Stop de autonome ontwikkelingsloop.

## Wat te doen
1. Stuur `SendMessage type="broadcast"`: "STOP — Keep Working modus wordt beëindigd. Rond je huidige taak af."
2. Wacht tot alle teammates hun huidige taak afronden
3. Schrijf een **eindsamenvatting** in `docs/session-log.md`:

```markdown
---
## Keep Working Sessie Samenvatting — [datum]
- **Iteraties:** [aantal]
- **Gedaan:**
  - [lijst van afgeronde taken]
- **Assets gemaakt/verbeterd:** [aantal + lijst]
- **Bugs gefixt:** [aantal + lijst]
- **Design beslissingen:** [lijst]
- **Open punten:** [wat nog niet af is]
- **Aanbevolen volgende stappen:** [top 3]
```

4. Update `docs/todo.md` met resterende taken
5. Sla de game state op als reschedule actief was
6. `SendMessage type="shutdown_request"` naar alle teammates
7. `TeamDelete` om het team op te ruimen
8. Presenteer de eindsamenvatting aan de gebruiker
