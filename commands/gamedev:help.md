# GameDev Help

Toon alle beschikbare gamedev commando's met uitleg.

## Beschikbare Commando's

### Kern
| Commando | Functie |
|----------|---------|
| `/gamedev:new-game` | Start een nieuw game project met agent team. |
| `/gamedev:keep-working` | **Autonome modus** — team werkt continu tot je stopt. |
| `/gamedev:keep-working:stop` | Stop de autonome modus. |
| `/gamedev:run` | Start/herstart de game in Godot. |
| `/gamedev:stop` | Stop de game. |
| `/gamedev:status` | Volledig project overzicht. |
| `/gamedev:list` | Toon alle projecten. |
| `/gamedev:build` | Exporteer de game. |
| `/gamedev:setup` | Controleer/installeer tools. |

### Design & Planning
| Commando | Functie |
|----------|---------|
| `/gamedev:design` | Game Design Document bewerken. |
| `/gamedev:style` | Art Style Guide bewerken. |
| `/gamedev:scene <naam>` | Scene maken/bewerken. |

### Art & Assets
| Commando | Functie |
|----------|---------|
| `/gamedev:art <beschrijving>` | Nieuwe asset opdracht (PixelLab + Python/Pillow). |
| `/gamedev:art:review` | Assets in review bekijken. |
| `/gamedev:art:approve <asset>` | Asset goedkeuren + integreren. |
| `/gamedev:art:revise <asset>` | Feedback geven op asset. |
| `/gamedev:art:palette` | Kleurenpalet beheren. |
| `/gamedev:assets` | Asset registry tonen. |

### Quality & Backup
| Commando | Functie |
|----------|---------|
| `/gamedev:test` | Test sessie starten. |
| `/gamedev:save` | Backup maken. |
| `/gamedev:help` | Dit overzicht. |

## Keep Working Mode

De krachtigste feature: `/gamedev:keep-working` start een **autonome loop** waarin het team continu werkt:

```
ASSESS → PLAN → ASSIGN → EXECUTE → REVIEW → TEST → DOCUMENT → REPORT → REPEAT
```

**Opties:**
- `focus:art` — Focus op visuele assets
- `focus:gameplay` — Focus op mechanics en game feel
- `focus:levels` — Focus op level/map design
- `focus:ui` — Focus op interface en menus
- `focus:story` — Focus op verhaal en dialogen
- `focus:polish` — Focus op bugs, juice, en afwerking
- `reschedule:on` — Hervat bij volgende sessie

**Stop:** `/gamedev:keep-working:stop` of zeg simpelweg "stop"

## MCP Integraties

| MCP | Gebruik |
|-----|---------|
| **PixelLab** | AI pixel art (characters, tilesets, objecten, animaties) |
| **Godot** | Direct engine control (run, scenes, debug) |

## Tips
- `/gamedev:keep-working` is ideaal voor langere sessies
- Het team werkt parallel — meerdere taken tegelijk
- Geef feedback wanneer je wilt — de loop stopt even voor jou
- `/gamedev:status` geeft altijd een actueel overzicht

Presenteer dit als een mooi geformateerd overzicht aan de gebruiker.
