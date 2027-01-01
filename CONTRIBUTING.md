# Add your factory to the library

You bring the blueprints and the facts. The 3D model, the step-by-step manual and the library tile are then made from them in the same style as the other factories, so you don't have to write any web pages.

## How it goes

1. Fork this repository, or make a branch if you were invited to it.
2. Copy `contributions/_template` to `contributions/<your-factory>`. The name has small letters, digits and hyphens, such as `computer-factory`. It becomes part of the page's address.
3. Fill the folder as described below.
4. If you have Python 3, run `python3 contributions/check.py`. The same check runs on your pull request.
5. Open a pull request to `main` and wait for the check to pass. Nothing goes live before it is merged. Please use a pull request even if you can change `main` directly, because the check only runs there.
6. After the merge, the model, manual and download are made and added to the [library](https://shronk-labs.github.io/Satisfactory/).

To change a factory later, change its folder the same way.

## What goes in the folder

| File | What it is |
|---|---|
| `project.json` | The facts about the factory, see below |
| `picture.jpg` | One screenshot of the whole factory, at most 1.5 MB. Used to get the model right |
| `blueprints/` | The `.sbp` and `.sbpcfg` file of every blueprint |
| `pictures/` | More screenshots (`.jpg`) if something is hard to see. You can leave this out |

Your blueprint files are in `%LOCALAPPDATA%\FactoryGame\Saved\SaveGames\blueprints\<name of your save>`.

Everything here is public. Keep real names, email addresses, save names and account ids out of the files, and out of signs inside the blueprints.

### project.json

Plain text only. Write short, whole sentences in English.

| Entry | What to write |
|---|---|
| `name` | Name of the factory |
| `author` | The name to credit |
| `sub` | One line: how many blueprints, machines and floors |
| `out` | What it makes: the number, then the rest. `["12.5", "motors a minute"]` |
| `needs` | Everything that goes in, power too: what, how much a minute, and how. Say which belt or pipe and where it enters, and if drones can bring it or it needs a direct line. Mark estimates as estimates |
| `size` | Width by length, and height, in metres |
| `recipes` | Alternate recipes to unlock |
| `prints` | Every blueprint file without its ending, and how many to place |
| `steps` | What to do by hand, in order: a title and a short text. These become the steps of the manual |
| `notes` | What people should watch out for. `[]` if nothing |
| `game` | Game version you made it in |
| `tested` | What you really tried in the game. "Not placed in the game yet" is a fine answer |

The list of parts to bring is made from the blueprint files.

## Design rules

These keep the factories in one style. If yours can't follow one, say so in the pull request.

- **Belts and pipes** run straight, with right-angle corners, and meet machines at a right angle. No loops or detours. Use as few different heights as you can.
- **Floors** and other structures are level with each other across all blueprints of the factory.
- **Power** is daisy chained: the first machine of a group is wired to a pole or outlet, the others to each other. Use few poles, and keep cables from running through machines where you can.
- **Snapping:** blueprints that touch each other should show a blue hologram, not yellow. Painted beams are 1 m thick, so keep their centre line at least 0.7 m from an edge that touches another blueprint.
- **Colours:** leave machines, belts, pipes and foundations in the game's default colours. Beams painted on purpose are fine.
- **Size:** each blueprint fits the Mk.3 Blueprint Designer.

## For whoever reviews it

The check finds missing files, wrong entries and common private details. It can't tell if a factory works. Before merging, look at:

- **Files changed:** only files in the contributor's own folder in `contributions/`. Be careful with changes to `.github/`, `index.html` or anything in `guide/`, `view/` or `vendor/`, because those run on the website or in the checks.
- **Notes from the check** about player names or ids.
- **The screenshot** for anything private.
