# ProjectBopis — Game Design Document

> **A pitch-facing document.** No code, no parameters, no jargon. This is what
> the game *is* and why it works that way.
>
> Technical specifications live in
> [Documentation/TechnicalDesignSpec.md](../Documentation/TechnicalDesignSpec.md).
> Build sequence lives in [Documentation/ProjectPlan.md](../Documentation/ProjectPlan.md).
> Narrative and world canon is owned by the design side and lives in
> [Lore_And_Design_Notes.md](Lore_And_Design_Notes.md) — this document
> summarises it for pitch purposes and does not extend it.
>
> **Rewritten 2026-09-13** for the change of setting. The previous 2098
> cyberpunk premise is discarded in full.
>
> Sections marked **Open** are genuinely undecided, not omissions. Sections
> marked **Under reconsideration** are ideas from the previous version that
> are neither confirmed nor dropped yet.

---

## Overview

**A gritty, noir third-person action shooter set in the Philippines, 2002.**

The narrative is heavy noir: dark, brooding, cynical, crime-focused, built
on morally compromised institutions and a protagonist who is rarely sure
who to trust. The action is John Woo — heroic bloodshed, extravagant and
stylish, kinetic gunfights that escalate into large set-piece shootouts.
Those two things live together on purpose: **the story stays grim while the
combat is deliberately extravagant.**

The identity is Filipino. Classic Filipino crime and action cinema — the FPJ,
Rudy Fernandez, Lito Lapid, Phillip Salvador tradition — informs the
attitude, locations, villains, firearms and larger-than-life action, rather
than the game leaning only on Hong Kong or American references.

The explicit goal is **not** "Max Payne in the Philippines." Max Payne and
John Woo are useful reference points for translating noir and cinematic
gunplay into a shooter; the game develops its own Filipino crime-noir
identity from there.

### The three pillars

**Grim story, extravagant action.** The narrative is dark and grounded; the
gunfights are stylised and spectacular. Neither is toned down to meet the
other.

**Filipino crime-noir, not a transplant.** The setting, the villains, the
weapons, the locations and the attitude come from the Philippines and its
own cinema. Hong Kong and American references are tools, not the template.

**Overlapping interests, not one conspiracy.** The corruption the story
exposes is a web of favours, protection arrangements, debts and people
taking their cut — criminals, police, businessmen, fixers and politicians
each pursuing their own interest. Not a single centralised villain behind
everything.

### Fidelity target: fun over fidelity

The visual bar is **the Xbox 360 era — Max Payne 3** — raised from an
earlier early-2000s bar to match the art the game now uses. Lighting leans
baked, with real-time lights used where they earn their place, decided scene
by scene. It runs at **60 frames per second on a Steam Deck** at its native
resolution and high settings, and at 1080p on a modest gaming PC; lower
settings stretch it to older PCs.

It buys performance headroom, which for a game built on large escalating
shootouts converts directly into more enemies on screen and a steadier frame
rate. It suits the material — fluorescent interiors, wet concrete and neon
read on strong shapes and colour rather than surface detail. And it keeps
scope honest for a project whose bottleneck is combat and story, not
rendering.

The test for any visual work is whether it makes the game more fun to play,
not whether it looks more expensive.

---

## Combat

### Action direction

The primary inspiration is John Woo's heroic-bloodshed films — Hard Boiled,
The Killer, A Better Tomorrow. The action language the game is reaching for:

- Extremely kinetic gunfights
- Dual-wielded firearms
- Diving or sliding gunfire
- Slow motion / bullet-time-style mechanics, if appropriate
- Destructible-feeling environments — shattered glass, debris, sparks,
  furniture, environmental chaos
- Dramatic standoffs
- Large, escalating shootouts
- Close-range pistol combat
- Stylised cinematic violence
- **Strong choreography and movement rather than static cover shooting**

That last point is the organising principle. The player is meant to be
moving through a fight, not hiding from it.

Crouching follows from that. It's a momentary stance for ducking behind
something or reloading under cover — the character only crouches while
standing still, and the moment the player moves they're up and moving again.
There's no crouch-walking.

The character moves with weight. Movement is deliberately paced slower than
stock animation, with longer strides — closer to Max Payne than to an arcade
shooter — so constant motion reads as purposeful rather than frantic.

### Shooting

Shooting feels like Max Payne 1 and 2. Hold the trigger and a gun keeps
firing at its own steady pace — pistols, duals and shotguns included — and
the guns are accurate: a bullet goes close to where you point. Running costs a
little accuracy, a dive costs none, and long bursts from automatic weapons
wander a little. Aiming brings the camera in but doesn't make you more
accurate; firing from the hip is fully effective. The skill is in moving,
diving and using slow motion, not in pacing the trigger.

Enemies fire each weapon its own way: short bursts from fast weapons, steady
single shots from the rest. Tougher enemies later fire longer bursts with
shorter pauses.

*Replaced (2026-10-15):* the previous accuracy model, where accuracy
loosened as you fired and the skill was pacing your trigger, came from the
game's earlier first-person design.

### Moves

- Dual-wielding is in (dual pistols, firing alternately — see Weapons), and so
  is slow motion (Focus). The **shootdodge** is playable with every gun type: a dive in any
  direction, the world slowing as you leave the ground, guns blazing, sliding
  to a stop on the floor where you keep firing — and reloading — until you
  choose to get up. Each dive costs Focus. The price is getting up: you can't
  shoot while scrambling to your feet.
- A **dodge roll** on its own key: a quick roll in any direction that enemies
  struggle to hit, with a moment of free slow motion partway through to line
  up the shots for coming out of it. You can't shoot mid-roll, but you can run
  straight out of the end of it.
- **The kneel**, borrowed from Vanquish: let go of the stick during a roll
  and it ends in a crouch, firing from the knee until you move off. Roll and
  crouch share one button: with a direction it rolls, without one it
  crouches.
- Dives and rolls stay hard to hit for a couple of seconds after you land.
- An empty gun reloads by itself. In slow motion you reload quickly, so
  Focus doubles as a way to reload under fire; let it go mid-reload and the
  rest of the reload carries on at normal speed.

### Open

- How "destructible-feeling" is delivered — cosmetic chaos versus mechanical
  destruction.

---

## Weapons

### Direction

Firearms of the period, drawn from Filipino action cinema as much as from
Hong Kong or Hollywood. The direction names **close-range pistol combat**
and **dual-wielded firearms** specifically, which makes handguns the centre
of the arsenal rather than one option among many.

### What exists today

The arsenal is built from period firearms, each with its own handling,
ammunition and reloading. In the game they go by plain names:

| In-game name | Inspired by |
|---|---|
| .45 Pistol | Colt 1911 |
| 9mm Pistol | Beretta 92 |
| .357 Revolver | a .357 revolver |
| Machine Pistol | Uzi |
| Pump-Action Shotgun | Mossberg 500 |
| Semi-Auto Shotgun | Benelli M4 |
| M4 Carbine | M4 |
| AKS-74U | AKS-74U |
| Sniper Rifle | SVD Dragunov |

The pistols and the machine pistol also come as dual pairs, and there is a
grenade launcher. A submachine gun inspired by the MP5 is planned: it fires
fast and with pinpoint accuracy, but each round hits lightly. The weapons' *roles*
were first designed for the previous premise and are open to revision.

Among them are **shotguns** — a semi-automatic one with
fast follow-up shots and a pump-action one, both loaded a couple of shells at a
time. In the spirit of DOOM's shotgun, they still hit at a distance; the price
is a very slow reload — and **dual pistols**. Dual pistols fire left, right, left, right for as long as
the trigger is held, and both guns reload together. The character carries them very
differently from a single gun: arms down and loose at the sides when not
fighting, both guns up and pointed when shooting — spread wide apart when
firing on the move, drawn in tighter when taking careful aim. Dual submachine
guns are planned to be carried the same way.

You keep every gun you find. Ammunition is shared by calibre, so the guns that
use the same rounds draw on one supply. A number key brings up a **weapon
wheel** — one slot per kind of gun — with that kind picked; the same key again
steps through the guns of that kind, and a click takes the one shown. The world
slows while the wheel is up, and you can keep moving. On a controller you hold
a button and point at a slot.
Weapons found on the ground give their ammunition if you already have that gun.
A second pistol puts a dual pair in your hands as its own selection, alongside
the single one. Drawing a gun takes a moment — you can't fire until it's up —
so switching weapons is a small commitment in a fight.

Every gun fires real bullets that travel through the world. At normal speed
you don't see them; slow motion is where the rounds become visible in the air.

**Focus** (the game's slow motion) is a toggle. The whole world — the hero included — drops to a crawl
while your aim stays quick, so you can place shots a normal-speed fight would
never allow. It runs on a meter that drains while it's on and refills as you
kill.

The kill that ends a fight gets a **kill cam**, after Max Payne 2: the world
sinks into deep slow motion and the camera finds the falling enemy. Each room
or arena picks its shot, or leaves it to chance:
- swinging round the body;
- a reverse shot from behind the dying enemy, back at you as you shoot;
- a still, high angle looking down on the fall.

You can keep firing into the body as it goes down. Every hit you take
reddens the edges of the screen for a moment, and a big hit, or a death,
washes the whole screen red. Badly hurt, the picture drains toward black and
white inside a throbbing red border. Get out of the fight for a few seconds
and you steady yourself back from the brink; anything more takes a first-aid
kit.

A single pistol is fired **one-handed**, the free hand hanging at the side;
the two-handed grip is saved for the heavier, high-powered pistol. Every shot
kicks visibly through the arm and shoulders, and rapid fire stacks the kick
rather than smoothing it away.

The previous version also had one weapon fire a visible, dodgeable
projectile, justified by future-tech physics. That justification is gone
with the setting. The projectile system itself is built and working and is
a natural fit for things like grenades or thrown weapons — but nothing in
the new direction has claimed it yet.

### Under reconsideration

Weapons encouraging playstyles rather than levels forcing them; a favourite
general-purpose weapon staying viable across most of the game; ammo as a
*soft* pressure that nudges you toward switching rather than stranding you.

### Open

- The actual weapon roster.
- How many weapons are carried at once.
- ~~Whether and how dual-wielding works mechanically.~~ Decided: dual pistols
  fire alternately and reload like any weapon (rather than being thrown away
  when empty). Whether other weapons, such as small submachine guns, can also
  be dual-wielded is open.
- What, if anything, uses the projectile system.

---

## Enemies

The enemies are people. Criminals, syndicate muscle, corrupt police,
private security, hired killers — the human fabric of a 2002 crime world.

That world, as the direction sketches it: kidnapping-for-ransom syndicates,
jueteng and illegal gambling networks tied to officials and law enforcement,
shabu trafficking and the wider drug trade, organised crime, vigilantism and
extrajudicial violence, and the post-EDSA political instability that sits
underneath all of it.

These are possible ingredients rather than a required roster — the game
doesn't need to reproduce specific real cases.

### Under reconsideration

The previous version's rule that enemies must **read at a glance** — distinct
silhouettes, behaviours and battlefield roles so the player can size up a
fight instantly. The synthetic premise it was written for is gone, but the
principle applies just as well to a syndicate enforcer versus a beat cop
versus a hired shooter.

### Open

- The enemy roster and how factions differ in play.
- Whether readability-at-a-glance stays a design requirement.

---

## World

### The Philippines, 2002

Not a stylised past — the real social, political, criminal and technological
atmosphere of the early-2000s Philippines. Real historical conditions form
the backdrop; the main plot stays fictional, so the game never has to rewrite
major events.

### Period texture

Nokia-era mobile phones and SMS culture, and everything that implies:
pre-smartphone communication, limited mobile internet, text messaging as a
tool for politics, rumours, threats, informants and criminal business.

CRT televisions and monitors. Jeepneys, buses, taxis, motorcycles and period
cars. Early-2000s Manila nightlife. Fluorescent interiors, concrete urban
spaces, rain and humid streets.

Karaoke bars, restaurants, hotels, warehouses, docks, police stations,
government offices, dense residential districts. Catholic imagery and other
distinctly Filipino environmental and cultural detail. Tabloids, radio and
television news. Political uncertainty and rumour. A mix of English and
Filipino/Tagalog where appropriate.

### The backdrop

Political instability after EDSA II and EDSA III. Public distrust of
politicians and institutions. Corruption and patronage networks. Police
corruption and criminal links. Military dissatisfaction and rumours of coup
plotting. Post-9/11 security anxiety, terrorism and insurgency in the
national atmosphere.

This is atmosphere and raw material, not a checklist the story must tick.

### Cinema references

For action language: John Woo — Hard Boiled, The Killer, A Better Tomorrow.
Max Payne, as a reference for translating noir and cinematic gunplay into a
shooter, not as a setting to copy.

For the Filipino identity: *On the Job* (crime, assassins, police, political
corruption, overlapping institutions), *BuyBust* (claustrophobic urban
combat in dense Filipino environments), *Metro Manila* (desperation, class,
crime, Manila), *Manila in the Claws of Light* (distinctly Filipino urban
darkness and noir foundations), and classic Filipino action cinema.

---

## Narrative

### Tone

Heavy noir. Dark, brooding, cynical, crime-focused. Morally compromised
institutions; betrayal, corruption and conflicting loyalties. The
protagonist is frequently unsure who can be trusted.

The story exposes **systems** of corruption rather than presenting good
against evil. The most believable version is an apparently ordinary crime —
a kidnapping, a murder, an organised-crime case — that gradually reveals
overlapping networks of criminals, police, businessmen, fixers and
politicians. Not one giant conspiracy: overlapping interests, favours,
protection arrangements, debts, and people taking their cut.

Humour can exist, but the lead is deliberately **not** Tequila from Hard
Boiled — no cheerful, cool swagger.

### The protagonist

A defined, authored character — the previous version's player-projection
protagonist is discarded.

Male, at least 35, preferably late 30s to early 40s. Dark, brooding, cynical.
Tired and experienced. Observant, suspicious, restrained. Dry or fatalistic
humour rather than playful banter.

Not a one-note angry tough guy: his darkness shows as quiet exhaustion,
distrust and resignation rather than shouting. He should keep some buried
moral line so the cynicism never becomes total nihilism — he expects
institutions and people to fail him, and still can't ignore innocent people
in danger.

His name is **Navarro**.

### A first case: the missing patrolman

Late at night, a patrolman radios in about something suspicious in a crowded
neighbourhood, says he'll take a look, and goes silent. Navarro is sent after
him. The patrol car isn't where it should be. A trail leads off the main street
and in between the houses, to a yard where the car sits hidden under a tarp,
with signs of a struggle. The patrolman is dead.

The men who did it see Navarro find the car, and the search turns into the
first big shootout: through houses knocked into one another, storerooms,
alleys and shacks the gang has taken over. Deeper in, the place shows what
it's for. Rooms where people were held, very recently: bedding, water,
leftover food, belongings. Some of them were children's: a school bag, small
shoes, a school ID. Nothing is shown beyond the things left behind.

At the heart of it, in a ramshackle house built up three floors, Navarro fights
through the last of them, too late to save anyone: the captives were moved out
just before he got there. What he finds instead is a stack of forged IDs and
passports made out for the missing, some with their photos and new names. He
takes them, and fights his way back out the way he came, to the yard where the
patrolman's body lies, as the police arrive. The patrolman hadn't stumbled on a
gang hideout. He'd found one
link in a trafficking pipeline.

### The second case: the restaurant

The forged passports lead to a counterfeiting operation run out of a
neighbourhood restaurant. A teenage street informant, Jun-Jun, confirms the
passport maker is inside, takes a few hundred pesos for it, and jokes that
he's too cheap.

He walks in meaning to ask questions and is recognised almost at once. Customers
and staff scramble for the door, and the first fight breaks out in the
dining room. It's broad daylight, and the restaurant is the biggest
building on the street, two floors of it: a dining room and a videoke bar
downstairs, a function hall over them. The gang comes at him in waves on
each floor, in off the street, down the stairs, over the balcony, until the
last of them break and run down the back stairs and out through the
kitchen. Behind the restaurant
is a whole block of storerooms, flats, a workshop and a print shop, joined
not by hallways but by back lanes, side gates and a plank laid across an
alley between rooftops. The fight goes building to building through those
lanes, round and back into the same courtyard from another side, as the
gang falls back building to building and moves across the block to meet him.
It's a chase: he keeps catching sight of the passport maker bolting out of
the room ahead, always one door away. And along the way the place gives up
what the ring runs:
smuggled goods, cash, blank passports. Past a yard behind the workshop, a run of
narrow back alleys winds round a block of houses, through a little
basketball court where they make a stand, and comes back to where it
started, at the door of the gang's safe house. Its back room has been
knocked through into the print shop.

At the heart of it is the room where the documents are made: printers, fake
seals, blank papers, passport photos, half-finished IDs matching the ones
from the first case. The forger, cornered, swears he only makes papers.
Threatened with the trafficking charge, he breaks. He never met the people
the passports were for and never asked; the order came through middlemen.
All he can give is where he delivered the last batch: a construction site.
Whoever is behind this has money, logistics and reach.
### The third case: the construction site

The forger's address leads to a big construction site on the edge of the
city, at night: an unfinished concrete tower behind a sheet-metal fence, with stacks of
rebar and hollow blocks, scaffolding, and work lights on stands. It looks
legitimate until he starts asking about the delivery, and the men in the yard
turn out not to be site security.

The first fight breaks out among the materials in the yard and spills into
the bare ground floor. From there it goes up. The tower is the whole level:
they shoot down from the floors above, from the scaffolding and across an
open shaft in the middle of the building, and he follows them up a concrete
stair that stops halfway, over a plank walkway across the drop, up a wooden
stair the workers knocked together, out along the scaffolding and up its
ladder, until he's on the open top of the frame with the city all round him.
On the way the site gives up its other use: packages that aren't building
supplies, trucks logged in late at night, a room somebody has turned into a
meeting place.

The site office is in the one finished corner of the building. In the
foreman's office are the papers for the forged passports, delivered here and
moved on; notes that keep mentioning "2 loads"; a voicemail that gives
nothing but a time; and, spread on the desks and pinned to the walls,
blueprints of buildings belonging to the politician they call The Despot,
with entrances, guard posts and service routes marked. Then the rest of them
come for the office. He fights his way back down by the other side of the
building, caught between floors on the stairs, down a scaffold tower and a
material ramp, and out through the yard as more of them arrive by van.

He thinks he's found who's behind it all. He's wrong: the plans were being
studied by The Despot's rival, The Criminal, and the site is only somewhere
to meet. But for now every piece seems to point at The Despot.

### The fourth case: over the roofs

He goes home with the papers, and they come for him there. The hit squad is
already at him when the level opens. In the struggle he wounds their leader,
who gets out of the door while the rest keep shooting.

His building is only where it starts. The leader doesn't run down to the
street, where their van is waiting: he runs up, and from the roof on it's a
chase over the rooftops of the neighbourhood, at night, wet after rain. Tin
roofs and concrete ones are built wall to wall, each a different height,
with rooms people have built on top of their houses, laundry, water tanks on
steel stands, aerials and pigeon coops, planks laid across the alleys,
ladders and a fire escape. Every step down onto a lower roof is one he can't
take back. He follows the wounded man by his blood across a big open roof
round the neighbourhood's water tank, up through a street of rooftop homes
and through one family's room, onto the tallest roof around, and back to the
water-tank roof from the other side as the rest of the squad closes in. It
ends on the last roof over the main road, too wide to jump, where the leader
has nowhere left to go.

Cornered, he gives up where the trafficking victims are: a pier warehouse.
Then a shot from somewhere out of sight kills him. For a moment the lead
glimpses the shooter, a woman, and then she's gone. To him she looks like an
assassin sent to silence a witness. His home is wrecked, the police are late,
and he has the place the voicemail never named.

### The fifth case: the pier

The leader's last words send him to a pier warehouse. He calls for backup on
the radio, and the detective who answers is one he trusts, an honest cop in
nobody's pocket. But waiting could mean the rest of the captives are moved,
so he goes in alone.

Through the dockside sheds, across a yard of stacked containers and through
the warehouse the traffickers run, he finds out on the quay what "2 loads"
meant: two containers of people, and only one still there. He opens it, and
the people inside walk out to his backup. He doesn't take them. There's
another warehouse.

The way to it is back over the yard he fought through, on top of the
containers, and down over the wall into the yard of the local boss whose
name has followed him all through the first act. On the boss's warehouse
floor his men keep coming for three or four minutes, until the boss comes
down to settle it himself. When it's over and he walks to the body, a can
rolls across the floor. He fires his last two bullets at it. The woman from
the roof is behind him. He pulls the trigger on an empty gun; she winks,
knocks him out, and leaves him alive. One load saved, one gone, and the
trail turns toward The Despot.

### The sixth case: The Despot's building

The second act opens somewhere Act I never went: The Despot's headquarters,
all glass, marble and money. He goes to ask why the politician's blueprints
were sitting with trafficking papers. The Despot waves it away: he owns half
the city, and a detective with a set of plans is no threat to him. It's
exactly how a guilty man would act, and he isn't the right one.

Then the building is attacked, hard, by men nobody can yet put a name to.
The fight runs from the top floor down, a different stair each time: across
the campaign floor's desks and posters, through glass meeting rooms where
everyone can see everyone, a function hall, the gallery over the lobby, the
kitchens, and the lobby itself as the attackers' main force comes in off the
street. In the car park below, The Despot is pinned in his car, and he keeps
them off it. He does it because it's his job, not because he believes him.

The police arrive fast and in force this time, and the chief takes over
everything: the scene, the evidence, the story. The attack becomes a reason
to go after The Despot's enemies, and the lead is told to keep his theories
to himself. He walks away with one thing the chief didn't take, a lead on
the attackers that points at a drug operation.

### The seventh case: the drug den

The lead from the headquarters takes him to a drug operation hidden in an
ordinary neighbourhood. He isn't there for the drugs: he wants the people
who attacked The Despot, and whether they're tied to the trafficking. It
starts as nothing much, an alley off the street and a row of houses knocked
together inside, and the guards try to run him off. It turns into a running
fight: through the houses downstairs and up, out over the yard behind them,
into a warehouse of hanging plastic and racked stock, where the men stop
being street thugs and start acting like soldiers.

Their reinforcements come through the yard gate in vans. In the office over
the garage he finds what he came for: the books tie the place to the money
behind the headquarters attack, and the stock to the network behind the
trafficking. For the first time the two are connected. There's one more
thing, half a reference to a planned job at a luxury hotel and casino, where
The Despot is due at a fundraiser.

The chief is delighted with the find, since it's useful against The Despot's
rival. The lead is less sure what the chief is for.

### The eighth case: the luxury hotel and casino

The reference from the drug den takes him to a luxury hotel and casino,
where The Despot is at a political fundraiser. He comes to stop another
attack before it reaches the people there, and he's too late: armed men are
already inside, and it turns into a gunfight through a building full of
guests and staff.

He goes looking for The Despot through the hotel: the lobby and the gallery
round it, the ballroom where the fundraiser was, the kitchens, the floor of
guest rooms and the suite he was meant to be in. Every place is empty of
him. The trail runs through the back of house into the casino next door,
where the hotel's enclosed rooms give way to a big, open floor of tables and
machines, and the casino's own security can't hold it.

He finds The Despot in the VIP room over the casino floor and gets him out,
the second time he has saved a man he has no reason to trust. On one of the
attackers is a plan of the hotel, the same drawing as a sheet of the
blueprints from the construction site. The blueprints may never have been
The Despot's at all.


### The ninth case: the fish port

The boat out of the city leaves from a working fish port before dawn, and
the feud follows The Despot there. He fights through the ice plant, the
auction hall and the cold storage to get the people in his care to the boat,
and on the way he learns the truth: the blueprints were the attackers', and
the man behind the trafficking and the attacks is The Criminal. At the boat
he is overpowered, his gun is used to kill one of The Despot's people, and
he is taken.

### The tenth case: the escape

Held to be killed, he breaks free and runs back through the same port,
through the parts he never saw and the rooms he knew from new sides, picking
up what weapons he can. At the end of the breakwater The Criminal is
waiting. He is shot twice and goes into the harbour. Cut to black: the end
of the second act.

### The eleventh case: the palengke

He wakes a day later, wanted for murder. A message brings him to a public
market, where Isa tells him the truth: she is a police officer, undercover,
and she pulled him out of the water. Armed men find them, and the two fight
together for the first time, round the market's stalls, lanes and passages,
and away in her car.

### The twelfth case: the gun workshops

Alone, while Isa looks for the victims, he goes into the compound that arms
The Criminal's men. He fights through its workshops to the man who runs his
gunmen, defeats him, takes what he needs from the armoury and wrecks the
rest. Isa calls: she has found the ship.

### The thirteenth case: the ship

With Isa covering him from across the basin, he fights through the docks to
the ship meant to carry the victims overseas, then alone along its decks,
round its deckhouse and up to the bow, where they are kept in a container. He
frees them, and Isa takes them to safety.

### The fourteenth case: the estate

At his hideout a man in a clean suit offers him his old life back if he
removes The Criminal. He refuses the offer and goes anyway, alone, through
the grounds of The Criminal's estate, his last stronghold, to the doors of
the house.

### The fifteenth case: the house

Inside, Isa's rifle comes back to help him, then she breaks away to hold off
the men behind. He finds The Criminal cornered in his own great hall. When
it is over, he kills him. At dawn, on a hill over the city, Isa chooses to
stay underground, and he watches the sun come up.

### Open

- **The story.** This is the current major design task: a plot that grows
  from the older cynical protagonist, Philippine crime-noir conditions,
  overlapping criminal and institutional interests, a personal reason for
  him to keep digging, and a structure that naturally escalates into
  spectacular John Woo-style encounters.
- **The protagonist's** history, profession, exact age, personal tragedy or
  motivation, and his connection to the main crime plot.
- Whether dialogue choices exist. The previous version had none, tied to
  the neutral protagonist; with an authored lead, that's no longer settled
  either way.

---

## Scope

### How levels play

The game is **linear**, not built from open arenas. You move forward through
places, and the fights happen in **rooms set up as encounters**: a handful of
enemies waiting inside, holding their ground. You burst in and use everything
you have — the dive, the roll, slow motion — to take them all down. They react
when they see or hear you, or the moment you step into the room, with a beat
of surprise before they open fire.

In an **arena fight**, once the shooting starts it never calms down. Break
line of sight and the enemies come after you: first to where they last saw
you, then sweeping the alleys from one end to the other, guns up.

### Arena mode

Beside the story, an **arena mode**: three arena maps, five levels each, every
level fought on the same map. The first level sends fifteen low-level goons;
the fifth sends fifty, starting with goons and ending with bulletproofed pros.

### Under reconsideration

The previous version's structure: a **linear campaign of at least ten
levels**, built on a repeating and escalating loop of encounter → sequence
→ level → campaign, with **linear navigation and nonlinear combat** —
mini-sandbox arenas where freedom comes from how you use the geometry rather
than from branching routes. *(The arenas are settled — see above: linear, room by
room.)*

None of that is discarded. None of it is confirmed. Each piece gets weighed
against what a noir story and John Woo action actually need.

### Deliberately open

- **Vehicles** — never guaranteed, still not.
- **Mission count and campaign shape** — depends on the story, which doesn't
  exist yet.

### Where the build is

The combat foundation is real and playable, now in third person — an
over-the-shoulder camera that moves in closer when aiming, and a fully animated
character. Working today:

- A character who carries his weapon lowered and raises it to fire, strafes
  while shooting, turns on the spot to follow the aim, and crouches into cover
  when standing still
- Weapons that keep firing while the trigger is held, each at its own pace and
  accuracy (Max Payne 1 and 2 as the model)
- A dodge roll that can end in a kneel, and a shootdodge you can reload in
  while lying on the floor
- Configured test-bed weapons with distinct handling, plus a shotgun and dual
  pistols
- A one-handed pistol stance, a heavier walking gait, and a visible kick on
  every shot
- A working projectile weapon with fragmenting impact
- Per-weapon fire rates and fire animation
- Scoped zoom
- Ammunition with magazines, a shared supply per calibre, and reloading
- Weapon and ammunition pickups, an unlimited weapon backpack, number-key weapon
  selection
- A composable HUD — reticle and ammo readout as separate, mix-and-match
  elements
- A minimal dot crosshair
- A first test enemy that carries a gun, patrols, and turns to keep the player in
  its sights, moving with the same animation as the hero
- Deaths staged like the films: a death fall, a body that stays on its feet
  jerking under sustained fire, then flies off the final bullets; a big enough
  blast throws it at once
- Enemies that flinch at every hit, and reel helplessly under concentrated fire —
  pin one down and you can keep it staggering, while the rest keep shooting
- The dead drop their guns, which clatter to the floor and can be picked up for
  the weapon or its ammunition
- Bullet impacts that match what was hit — dust, sparks, splinters and bullet
  holes, and blood on people — each with its own sound; a headshot sounds
  different. Muzzle flash, weapon sound
- Scripted moments: enemies you overhear talking before they know you are
  there — they speak, gesture, walk and turn to each other, and either play
  the scene out or break off the moment they spot you; a scene can also start
  the fight on a line of dialogue
- Enemies that call out in a fight — spotting you, reloading, hurt, a friend
  down, a grenade at their feet — kept from talking over each other, with
  room for a Tagalog voice set alongside the English placeholders
- Rounds that miss you crack past your head, from the side they passed on
- Gunshots that carry and fade with distance; reloads and drawing a gun have
  their own sounds
- Footsteps that sound like the floor, and a thud when you land a dive, a roll
  or a fall
- The body leans into turns when running or walking; slow motion can be cut
  short mid-dive
- A weapon wheel for picking guns, with the world slowed while it's open
- A melee strike with the gun in hand that staggers the enemy for the follow-up
  shot; the wheel's first slot sets whether the grenade key throws or strikes
- People built from a character creator — varied Filipino faces, skin tones,
  hair and clothing, men and women — plus a creator for authoring the look
  of named characters. Women are planned as civilians and one story character
- Enemy voices that differ from man to man even when they share a set of lines
- Enemies who hold their fire rather than shoot through a friend in the way
- Music that sets the mood and changes as you move through a level, unaffected
  by slow motion
- Rooms that send in reinforcements in waves as a fight thins out
- A level ending: the screen fades out and the next level begins

All of it was built under the old premise, and all of it is **implementation
state rather than canon** — the test bed the new direction gets evaluated
against. The systems are setting-agnostic; the art and the roles they were
tuned for are not.

Next: the story. Then enemies — which is when this becomes a game rather than
a shooting range.

---

## Document map

| Document | Purpose | Owner |
|---|---|---|
| **GameDesignDocument.md** | What the game is. Pitch-facing, non-technical. | Design |
| **Lore_And_Design_Notes.md** | Narrative and world canon. | Design |
| **TechnicalDesignSpec.md** | What the design asks of the codebase. | Implementation |
| **ProjectPlan.md** | Ordered build sequence. | Implementation |
| **ProgressLog.md** | Dated session history and decisions. | Implementation |

---

## Changelog

- 2026-08-09 — Initial skeleton created.
- 2026-08-09 — Rewritten against locked canon from `Lore_And_Design_Notes.md`.
- 2026-08-12 — Enemies deferred behind a weapon-focused phase.
- 2026-08-17 — Projectile-weapon assignment reversed to the close-range rifle.
- 2026-08-30 — First-person rig restructured; first weapon tuning pass.
- 2026-08-31 — **Rewritten as a non-technical pitch document.** Implementation
  detail moved to `TechnicalDesignSpec.md`. Fidelity target recorded.
- 2026-09-13 — **Rewritten for the change of setting: Philippines 2002,
  noir narrative, John Woo action, authored protagonist.** The 2098 cyberpunk
  premise, synthetic enemies and neutral protagonist are discarded. Previous
  gameplay ideas are marked *under reconsideration* rather than removed, per
  the new direction. Fidelity target retained — it sits naturally with a
  2002 setting.
- 2026-10-05 — **Now a third-person game.** Overview and "Where the build is"
  updated: over-the-shoulder camera, animated character, crouch as momentary
  cover.
- 2026-10-06 — Shotguns: semi-auto and pump-action variants, range with a slow
  reload as the drawback.
- 2026-10-07 — Single pistol fired one-handed (two-handed kept for the
  high-powered pistol); heavier, slower gait; visible recoil on every shot.
  Dual pistols spread apart when firing on the move, tighter when aiming; dual
  SMGs planned the same way. Crosshair simplified to a dot.
- 2026-10-08 — All guns to fire real, travelling bullets, visible only in slow
  motion. Weapon and ammo pickups: carry everything, shared ammo per calibre,
  number keys by category, a second pistol unlocks duals. Drawing a gun
  animates and briefly blocks firing.
- 2026-10-09 — Focus (slow motion; not called "bullet time", a trademarked name): a toggle slowing the whole world (the hero too, aim
  stays quick), on a meter refilled by kills.
- 2026-10-14 — Player moves: a dodge roll with a moment of slow motion, the
  kneel (hold the roll button), evasion that lingers after a dive or roll,
  automatic reloads, reloading on the floor after a dive.
- 2026-10-15 — **Shooting reworked to feel like Max Payne 1 and 2:** every gun
  fires while the trigger is held, guns are accurate, running costs a little
  accuracy; enemies fire each weapon its own way. The earlier
  trigger-pacing accuracy model is retired.
- 2026-10-16 — The game is linear, with fights set up as room encounters
  (enemies waiting in rooms, set off when you enter). Hit indicators and shell
  casings added to the build.
- 2026-10-21 — Overheard enemy conversations (scripted scenes that can break
  off or start the fight) and enemy combat call-outs added to the build.
- 2026-10-24 — Weapon wheel; bullet, near-miss, footstep and landing sounds;
  blood on hits; people from a character creator, men and women (women planned
  as civilians and one story character); enemy voices that vary; enemies hold
  fire for their friends.
- 2026-10-25 — Music that changes through a level; reinforcements in waves; a
  level ending.
- 2026-10-26 — The first final gun models: a Mossberg pump shotgun, an M4
  rifle, Beretta 9mm pistols and 1911 .45 pistols. Guns move as they fire (slides, pumps), spent
  magazines drop to the floor on reloads, and hands hold each gun the way it's
  built. The number keys now run pistols, shotguns, SMGs, rifles and sniper
  rifles; the grenade launcher is set aside for now.
- 2026-10-27 — The visual target is raised to the Xbox 360 era (Max Payne 3),
  running at 60 frames per second on the Steam Deck. Planned: calmer
  walk-around stretches with civilians to interact with; fights stay at about
  six enemies at a time. Controllers get aim assist (a gentle lock-on) and
  smoother turning.
- 2026-10-28 — Roll and crouch on one button; the kneel after a roll no longer
  needs a button held, so it works with a controller. The MAC-11 is replaced
  by an Uzi, for the player and enemies. Pistols are carried with the hammer
  cocked, and their slides lock back on the last shot until a reload. Picked
  for later: a Benelli M4 semi-auto shotgun and an SVD sniper rifle. Healing
  arrives: first-aid kits, up to three carried, each restoring half of your
  health at the press of a button.
- 2026-10-29 — Ammo split further by gun: the .45 and 9mm pistols no longer
  share rounds. The Uzi becomes the machine pistol, with its own ammo, and an
  MP5 submachine gun is planned with ammo of its own. The sniper rifle gets
  its own ammo pickups, and so do the rifle and both shotguns. On-screen
  messages ("Picked up 24 .45 rounds") stack up to five at a time and fade
  after a few seconds.
- 2026-10-30 — The Benelli M4 semi-auto shotgun and the SVD sniper rifle are
  in, their bolts cycling with each shot and staying open on the last. Every
  gun's moving parts were reworked to the same standard. In slow motion you
  now reload quickly instead of losing the slow motion. A second assault
  rifle is planned: an AK-74u that fires fast and hits hard but sprays, beside
  the accurate, slower-firing M4. The MAC-11 is gone from the project. The
  AKS-74U is now in, stockless, with its own ammunition, and every gun has
  its in-game name (see Weapons). The fight's last kill gets a slow-motion
  kill cam, and big hits flash the screen red.
- 2026-10-31 — The kill cam gets three shots: the swing round the body, a
  reverse shot from behind the enemy back at you, and a still high angle.
  Each room picks one, or a random one plays. The camera now stops and
  lingers rather than pass through walls or into the body. Hits land harder
  on screen, and badly hurt, the world drains of colour until you get out of
  the fight and catch your breath. Picking up a gun only switches to it if
  it's a step up. Melee arrives: a strike with the butt of whatever gun you
  hold, which staggers the man in front of you and sets up the shot. The
  weapon wheel's first slot picks whether the grenade key throws or strikes.
- 2026-11-07 — The lead has a name, Navarro, and a first case: the missing
  patrolman, from a night search through a crowded neighbourhood to a
  trafficking gang's three-storey hideout.
- 2026-11-08 — Planned: story moments where Navarro stops to look at
  something. He walks up, crouches or reaches, and says a voiced line, with
  subtitles if you want them. The ones you can miss are counted quietly
  toward achievements and never shown on screen, so there's no reason to
  replay a level hunting for one you passed.
- 2026-11-13 — A second case: the restaurant that fronts the forgers, a
  block of buildings joined by back lanes and a ring of back alleys, and the
  first fight that comes in waves. The lead's name is not final.
- 2026-11-23 — In the quiet stretches between fights the gun is put away
  and the screen clears, leaving only what you need to talk and look around;
  it all comes back when the shooting starts. The last kill of a fight is
  now watched until the body is down. A dive lands with a grunt and the
  thud of a body hitting the ground.
- 2026-11-25 — A third case: a construction site, fought up through an
  unfinished concrete tower and back down the other side, where the trail
  seems to point at a powerful politician.
- 2026-11-28 — The campaign is now three acts and fifteen missions. A fourth
  case: a hit squad at the lead's home, the wounded leader chased over the
  neighbourhood's rooftops to the last roof over the main road, and a woman
  who silences him.
- 2026-11-28 — A fifth case closes the first act: the pier warehouses, one container of
  people saved and one gone, and the woman again, who could have killed him
  and didn't.
- 2026-11-28 — A sixth case opens the second act: The Despot's headquarters,
  fought from the top floor down after an attack on the building, and The
  Despot saved by the man who suspected him.
- 2026-11-29 — A seventh case: the drug den, fought from an alley and a row of
  knocked-together houses into a warehouse and up to its office, where the
  attacks on The Despot and the trafficking are first tied together.
- 2026-11-29 — An eighth case: the luxury hotel and casino, fought from the lobby through
  the function rooms, the guest floor and the back of house to the casino
  floor, where The Despot is saved a second time and the blueprints start to
  mean something else.
- 2026-11-29 — Level names for all fifteen missions, and the last seven cases: the fish
  port and the escape from it, the palengke, the gun workshops, the ship, and
  the two halves of the assault on The Criminal's estate, ending at dawn.
- 2026-11-29 — First shells of Missions 2 to 15 in the engine: the rooms of each
  level, in materials that suit them, ready to walk.
- 2026-12-05 — Overheard conversations: at least three a level, gunmen talking before a
  fight, heard from cover or the next room. Being seen cuts them short and starts the fight.

