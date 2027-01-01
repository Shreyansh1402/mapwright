# Mapwright Studio

A browser tool for India's constituency maps. It has two parts:

- **Results** shows who won every assembly seat (4,123 seats in 31 states and union territories) and every Lok Sabha seat (543 seats, 2009 to 2024), for the whole country or one state at a time. Each seat shows the top four candidates of every election on record (name, party, votes and vote share), by-elections with every candidate, and a one-page profile. A Lok Sabha seat also lists the assembly seats inside it, with the top four of each. By-elections can be counted on the map and in the totals with one tick.
- **Blank maps** gives an empty map of any state, or several states together on one sheet (assembly seats, Lok Sabha seats, districts, or all states), that you fill yourself: type or paste values into the seat list, select several seats at once, colour and label them, then export the map. A heatmap switch colours every seat by one number on a smooth ramp, with a choice of colours, rank or log spread, a pinned middle value, and an optional blur that turns the map into a smooth heat surface.

Bringing in an Excel or CSV file opens a step-by-step dialog: pick the sheet, the seat column and the columns you want, clean the values, filter rows, and decide how several rows for one seat combine, with a preview before anything goes on the map. Labels can be limited to the seats that have data, and a from/to range can blank out the rest.

In Results, Play years runs through every election from oldest to newest. Animations stay off on devices set to reduce motion.

Maps stay fixed in their frame. A navigator at the bottom right zooms and moves them (arrows, + and −, a slider, whole map, bigger map), and the arrow, + / − and 0 keys do the same. Pinch or Ctrl + wheel also zooms.

Saving a picture asks for the map name and whether to save the entire map or only the zoomed view on screen, and shows a preview first.

Everything runs in the browser. There is no server and no sign-in, and nothing you type is sent anywhere. Saved work stays in the browser you made it in.

## Open it

### As a website (GitHub Pages)

1. In this repository, open **Settings**, then **Pages**.
2. Under **Build and deployment**, set **Source** to "Deploy from a branch".
3. Choose branch `main` and folder `/ (root)`, then save.

After a minute or two the page is served at `https://<your-username>.github.io/mapwright/`.

### On your own computer

The page loads its map and results files as it needs them, so it must be served rather than opened by double-click.

```bash
git clone https://github.com/Shreyansh1402/mapwright
cd mapwright
python -m http.server 8000
```

Then open http://localhost:8000 in a browser. An internet connection is needed the first time, because the page loads three libraries (d3, topojson, SheetJS) from cdnjs and its fonts from Google Fonts.

## What is in this folder

| Path | What it is |
| --- | --- |
| `index.html` | The whole app: page, styles and script in one file. |
| `geo/india-ac.json` | Assembly-seat boundaries for all of India. |
| `geo/st/<CODE>.json` | Assembly-seat boundaries for one state, in more detail (31 states, plus the older seats of Assam and Jammu & Kashmir). |
| `geo/pc.json` | Lok Sabha seat boundaries. |
| `res/<CODE>.json` | Assembly results for one state, every election on record (31 states, plus the older seats of Assam and Jammu & Kashmir). |
| `res/LS.json` | Lok Sabha results, 2009 to 2024. |
| `res/index.json` | The list of states, with the latest tally for each. |
| `tools/` | The scripts that built the files in `res/` (`build_results.py` for assemblies, then `build_redrawn.py` for Assam and Jammu & Kashmir, and `build_ls.py` for the Lok Sabha). Kept for reference: they expect the source data in fixed folders and will need their paths changed before they run anywhere else. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

State codes are the usual two letters (`PB` Punjab, `UP` Uttar Pradesh, `TS` Telangana, and so on).

## Data and credits

- **Boundaries**: [DataMeet India community maps](https://github.com/datameet/maps), shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Assembly seats are from the 2008 delimitation file; Lok Sabha seats are from the 2019 file. Shapes were simplified and repaired for the web.
- **Present assembly seats of Assam**: the Election Commission of India's 2026 results map, collected in [saisantoshv3/assemnbly_gis_files](https://github.com/saisantoshv3/assemnbly_gis_files). That repository states no licence. Districts of these seats follow Wikipedia's list of constituencies.
- **Present assembly seats of Jammu & Kashmir**, and the Lok Sabha outlines used to group the new seats: [shijithpk/2024_maps_supplement](https://github.com/shijithpk/2024_maps_supplement) (Unlicense).
- **Results up to May 2023**: TCPD Indian Elections Data v2.0, Trivedi Centre for Political Data, Ashoka University (Lok Dhaba), read from the copy in [albinpjames/Election-Statistics](https://github.com/albinpjames/Election-Statistics).
- **General elections from late 2023, and by-elections from March 2022 to October 2026**: the Election Commission of India's statistical reports and by-election index cards, as packaged by [in-rolls/eci_results](https://github.com/in-rolls/eci_results) (MIT licence). This covers 20 assembly elections, 157 assembly by-elections and 9 Lok Sabha by-elections, plus turnout and electors for the 2024 Lok Sabha election.
- **Cross-check, and the 2024 Lok Sabha winners and runners-up**: Election Commission results pages gathered by [thecont1/india-votes-data](https://github.com/thecont1/india-votes-data) (MIT licence). Where both collections cover an election, every seat's winner agrees.

The Election-Statistics repository does not state a licence. The figures in it are official election results. If you plan to republish this data widely, check the terms of the original sources first.

## Known gaps

- Assam (2023) and Jammu & Kashmir (2022) were redrawn. Assam 2026 and Jammu & Kashmir 2024 are shown on the present seats; earlier years use the older seats on their own map (`AS-old`, `JK-old`), so seats cannot be compared across the redrawing. Lok Sabha maps still use the 2019 boundaries throughout.
- 24 city seats (20 in Gujarat, 4 in Madhya Pradesh) and Sikkim's Sangha seat have results but no outline on the map.
- By-elections run to October 2026. Older by-elections (before 2022) have no polling date in the source, so they show the year only.
- Each seat keeps the top eight candidates of its latest general election and the top four of earlier ones. By-elections keep every candidate.
- The assembly seats listed inside a Lok Sabha seat show their own assembly election results. How the Lok Sabha vote split across those assembly seats is not in the data.
- "Votes by party" adds up those leading candidates, so a small party's total can miss seats where it finished lower.
- Ten Arunachal Pradesh seats in 2024 and three by-elections were won unopposed, so they have no votes.
- On a blank map of several states, district shapes and seat boundaries come from each state's own file. Neighbouring-seat lookups do not cross a state border.
- Ladakh is shown inside Jammu & Kashmir on the Lok Sabha map, as in the 2019 file.
- There is no census data (literacy, community mix and so on). Add your own through the Data step or the seat notes.
- The "what if" swing tool applies one uniform swing to every seat. Treat its output as a rough estimate.
