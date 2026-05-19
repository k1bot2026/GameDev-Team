# Game Design Principles Reference

## Core Loop Design

The core loop is the repeated cycle of actions the player performs most often. It should be satisfying on its own before any meta-systems are added.

### Structure
```
Action -> Challenge -> Reward -> Progression -> (repeat)
```

### Examples by Genre
- **Platformer**: run/jump -> navigate obstacles -> reach checkpoint -> unlock new area
- **Roguelike**: explore -> fight enemies -> collect loot -> power up -> die -> restart with knowledge
- **RPG**: explore -> encounter -> battle -> gain XP/loot -> level up -> explore harder areas
- **Puzzle**: observe -> plan -> execute -> solve -> get new harder puzzle

### Designing Your Loop
1. Define the single most frequent player action (running, shooting, matching, building)
2. Make that action feel great in isolation (tight controls, good feedback)
3. Layer challenge on top (enemies, time pressure, resource constraints)
4. Add reward for overcoming the challenge
5. Ensure the reward feeds back into enabling more/harder action
6. Test the loop with zero content; if it is fun with programmer art, the design is solid

---

## Genre Patterns

### Platformer
- Precision movement is the core mechanic
- Levels teach one mechanic at a time, then combine
- Difficulty from environment complexity, not unfair surprises
- Checkpoints: generous for casual, sparse for hardcore
- Collectibles add exploration depth to movement mastery
- Wall jumps, dashes, and double jumps are common progression unlocks

### RPG
- Character growth drives engagement
- Meaningful choices (stats, skills, dialog, story branches)
- Combat system depth: simple to learn, layers of strategy to master
- Economy: gold sinks prevent hoarding, shops offer meaningful upgrades
- Pacing: alternate exploration, story, combat, and downtime
- Side quests add optional depth without blocking main progression

### Roguelike
- Procedural generation for replayability
- Permadeath (or meta-progression to soften it)
- Item/ability synergies create emergent gameplay
- Runs should feel different each time
- Information as currency: learning enemy patterns, item effects
- Balance randomness with player skill influence on outcomes

### Puzzle
- Rules must be clear and consistent
- Introduce mechanics one at a time, then combine
- "Aha!" moments are the core reward
- Difficulty from complexity, not obscurity
- Allow players to skip or get hints to avoid frustration walls
- Each puzzle should teach something that is useful later

### Shooter (Top-Down / Side-Scrolling)
- Weapon variety with distinct tactical roles
- Enemy variety forcing different approaches
- Bullet patterns: readable, dodgeable, fair
- Power-ups create temporary power spikes
- Boss fights as skill tests
- Screen readability: player bullets vs enemy bullets must be visually distinct

### Metroidvania
- Interconnected world map with gated areas
- Abilities as keys: new movement/combat abilities open previously blocked paths
- Backtracking should reveal new content, not just retreading
- Map system essential for navigation
- Sequence-breaking adds depth for experienced players
- Environmental storytelling through world design

---

## Player Motivation and Flow State

### Flow State
The balance between challenge and skill where players are fully engaged:
- Too easy = boredom
- Too hard = frustration
- Flow = challenge slightly above current skill, with clear goals and immediate feedback

### Motivation Types
- **Intrinsic**: curiosity, mastery, autonomy, self-expression
- **Extrinsic**: scores, achievements, unlocks, leaderboards
- Best games layer both: mastery of mechanics (intrinsic) with visible progression (extrinsic)

### Maintaining Flow
- Gradually increase difficulty as player skill grows
- Provide clear short-term goals at all times
- Give immediate feedback on every action
- Remove friction from the core loop (fast respawn, quick restart)
- Allow players to self-select difficulty (optional challenges, difficulty settings)

---

## Difficulty Curves and Pacing

### Difficulty Curve Shapes
- **Linear**: steady increase, predictable, can become monotonous
- **Stepped**: plateaus between spikes (teach, practice, test, repeat)
- **Sawtooth**: peaks (bosses) followed by valleys (calm exploration), most common
- **Exponential**: gentle start, steep late-game; risks losing casual players

### Sawtooth Pattern (Recommended)
```
Difficulty
^
|    /\      /\        /\
|   /  \    /  \      /  \
|  /    \  /    \    /    \
| /      \/      \  /      \
|/                \/        \
+----------------------------> Time
  Level  Boss  Rest  Level  Boss
```

### Pacing Tools
- **Tension**: combat, time pressure, resource scarcity, narrative stakes
- **Release**: safe zones, shops, dialog, exploration, humor
- **Rhythm**: alternate tension and release in predictable patterns
- **Surprise**: occasional spikes (ambush, twist) to keep attention
- Never sustain maximum intensity for long; players need breathing room

---

## Reward Systems and Feedback Loops

### Reward Types
- **Immediate**: coins, health drops, score increments (every few seconds)
- **Short-term**: level completion, new ability, equipment upgrade (every few minutes)
- **Long-term**: story revelations, area unlocks, final upgrades (every session or longer)
- Layer all three; players always have something to work toward at every timescale

### Feedback Loops
- **Positive feedback loop**: success makes you stronger, leading to more success (power fantasy; cap it to prevent runaway imbalance)
- **Negative feedback loop**: falling behind triggers catch-up mechanics (rubber-banding; keeps game competitive and reduces frustration)

### Reward Schedules
- **Fixed ratio**: reward every N actions (predictable, reliable; e.g., XP per kill)
- **Variable ratio**: reward on random chance (addictive, exciting; e.g., loot drops)
- **Fixed interval**: reward every N minutes (pacing tool; e.g., daily login)
- Best games mix schedules: fixed XP + variable loot + fixed boss rewards

### Juice as Reward
Every positive action should feel rewarding through:
- Visual feedback (flash, particles, screen effect)
- Audio feedback (satisfying sound effect)
- Numerical feedback (damage numbers, score popups)
- Camera feedback (subtle shake, zoom)

---

## Teaching Through Gameplay

### The Tutorial Problem
Players skip text tutorials. Teach through doing instead.

### Level-Based Teaching Pattern
1. **Introduce** the mechanic in a safe environment (no fail state)
2. **Practice** with a simple challenge using only that mechanic
3. **Test** with a harder challenge or combination with prior mechanics
4. **Surprise** with a twist or creative application

### Environmental Teaching
- Place items/obstacles to naturally demonstrate mechanics
- Use visual language to guide attention (light, color, motion)
- Block dangerous paths until the player has the skills to handle them
- Let players discover interactions organically

### Rules for Good Teaching
- One new concept per section/level at most
- Never explain what the player can discover themselves
- If many players fail at the same point, the level is the problem, not the player
- Provide a safe space to experiment before testing understanding
- Contextual, just-in-time hints beat front-loaded information dumps

---

## Game Feel (Juice)

### Screen Shake
```
Use cases: explosions, heavy attacks, taking damage, boss actions
Parameters:
- Intensity: 2-4 pixels (light), 6-10 pixels (heavy)
- Duration: 0.05-0.1s (light), 0.2-0.4s (heavy)
- Decay: rapid falloff feels punchy; linear feels rumbling
- Direction: random offset per frame, or biased toward impact direction
```

### Hitstop (Freeze Frames)
Pause the game for 2-5 frames on heavy impacts:
- Both attacker and target freeze momentarily
- Communicates impact weight
- 50-80ms is typical
- Apply to critical hits, boss attacks, parries

### Particles
Essential feedback layer:
- Dust puffs on landing/running
- Sparks on weapon clashes
- Blood/hit particles on damage
- Debris on destruction
- Trail particles on fast-moving objects
- Keep particle count reasonable for performance

### Squash and Stretch
- Landing: squash (wide, short) for 2-3 frames
- Jumping: stretch (tall, narrow) during ascent
- Attacking: stretch weapon/limb in swing direction
- Bouncing: alternate squash/stretch
- Subtle application goes a long way; 10-20% deformation is usually enough

### Additional Juice Techniques
- **Knockback**: push entities away from damage source
- **Flash white**: 1-2 frames of white overlay on taking damage
- **Slow motion**: brief time scale reduction for dramatic moments
- **Camera zoom**: slight zoom on critical events
- **Damage numbers**: floating text showing damage dealt
- **Sound pitch variation**: randomize pitch +/- 10% on repeated sounds

---

## Balancing Formulas

### Linear Scaling
```
value = base + (level * increment)
Example: health = 50 + (level * 10)
Level 1: 60, Level 10: 150
```
Simple, predictable, eventually feels flat.

### Exponential Scaling
```
value = base * (growth_rate ^ level)
Example: xp_required = 100 * (1.5 ^ level)
Level 1: 150, Level 5: 759, Level 10: 5766
```
Creates accelerating curves. Use for XP requirements, costs.

### Diminishing Returns
```
value = max_value * (1 - e^(-rate * input))
```
Good for stats that should cap: defense, speed, critical chance.

### Practical Approach
1. Set values by feel first (playtest, not spreadsheets)
2. Record what feels right
3. Find a formula that approximates those values
4. Use the formula to extrapolate to content you have not yet playtested
5. Playtest the extrapolated content and adjust the formula
6. Iterate

---

## Progression Systems

### Types
- **Skill progression**: player gets better at the game (knowledge, reflexes)
- **Character progression**: character gets stronger (stats, abilities, equipment)
- **World progression**: new areas, story revelations, environmental changes
- **Meta progression**: permanent unlocks across runs (roguelike upgrades)

### Designing Progression
- Each unlock should change how the player approaches the game
- Avoid purely numerical upgrades ("5% more damage"); add new capabilities
- Gate content behind abilities, not arbitrary level requirements when possible
- Show players what they are working toward (visible locked content)
- Pacing: front-load frequent small rewards, space out later rewards more

### Ability Unlock Order
For Metroidvania/ability-based progression:
1. Movement ability (dash, double jump, wall climb)
2. Combat ability (new attack type, ranged option)
3. Exploration ability (swim, break walls, see hidden paths)
4. Repeat cycle at increasing power

---

## Economy Design Basics

### Currency Flow
```
Sources (income) -> Player Wallet -> Sinks (spending)
```

- **Sources**: enemy drops, quest rewards, selling items, resource gathering
- **Sinks**: shop purchases, upgrades, repairs, consumables, unlocks

### Rules
- Sinks must keep pace with sources, or currency becomes meaningless
- Multiple currencies for different progression tracks (gold for gear, gems for cosmetics)
- Never let the player buy everything; force meaningful choices
- Prices should reflect both power and desirability
- Include money sinks at every stage of the game, not just early

### Pricing Guidelines
- Common consumable: 1-5% of player's expected income per stage
- Meaningful gear upgrade: 30-60% of expected income over a gameplay section
- Top-tier item: requires saving or grinding across multiple sections
- Vendor sell price: 25-50% of buy price (prevents infinite buy/sell exploits)

### Inflation Prevention
- Scale prices with progression
- Introduce new currency tiers
- Offer expensive cosmetics or optional upgrades as late-game sinks
- Limit inventory or storage capacity
