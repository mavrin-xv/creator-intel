# Hook types

> Shipped example. Replace with your own: see docs/build-your-own-canon.md in the pack repo.
> `hooks.py` reads its rule table from the `hooks` section of a config JSON when you pass `--config` (defaults: `templates/creator-intel.example.json`). That JSON is the slot; this table describes the shipped rules.

The hook is what is said and shown in the first 3 seconds (the first post of a thread, the first slide of a carousel). `hooks.py` labels it with these rules; a hook can carry several labels.

| Type | Signal | Example (invented) | Works because |
|---|---|---|---|
| number | count, price, time | "5 mistakes that flatten your loaf" | Specific, promises a finite list |
| question | asks the viewer | "Is this overproofed?" | Viewer answers in their head and waits to check |
| provocation | attacks a habit or belief | "Stop buying bread flour for focaccia" | Threatens something the viewer does |
| promise | names the payoff | "Whole wheat sourdough without the brick" | Clear reward, clear audience |
| story | opens inside a moment | "Last week I threw out four loaves" | Curiosity about what happened |
| shock | extreme or surprising claim | "The worst advice in bread baking" | Pattern break |
| fact | claim about the world | "Most people underbake their bread" | Viewer checks whether they are "most people" |
| pov | role or scene | "POV: your starter finally doubles" | Identification |
| contrast | X vs Y, before and after | "Bakery vs home oven: blind test" | Two outcomes, viewer picks a side |
| statement | none of the above | "Beginner sourdough, start to finish" | Often the weak ones; check their scores |

## Formulas that repeat across niches
- Nobody tells you X.
- Stop doing X (if you want Y).
- I did X N times so you don't have to.
- N mistakes that cause Y.
- The reason your Y fails is not X.
- You are doing X wrong.
- Here is what N hours/days/dollars of X gets you.
- If you are a [role], watch this before [action].
- Most people think X. Actually Y.
- This $N thing replaced my $M thing.

## Traits worth counting
Words in the hook (short hooks under 10 words dominate Shorts), "you" in the hook, a number, first person. `hooks.py` prints these per set so you can compare a creator's outliers to their normal posts.

## Visual hook
The script cannot see the first frame. Note it by hand: result shown first, text on screen, motion in the first second, face or no face.
