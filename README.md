# Mapwright Studio

A browser tool for India's constituency maps. It has two parts:

- **Results** shows who won every assembly seat (4,120 seats in 31 states and union territories) and every Lok Sabha seat (543 seats, 2009 to 2024), with each seat's past elections, a one-page profile, and tools to recolour the map or analyse your own sheet against it.
- **Blank maps** gives an empty map of any state (assembly seats, Lok Sabha seats, districts, or all states) that you fill yourself: type or paste values into the seat list, select several seats at once, colour and label them, then export the map.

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
| `geo/st/<CODE>.json` | Assembly-seat boundaries for one state, in more detail (31 files). |
| `geo/pc.json` | Lok Sabha seat boundaries. |
| `res/<CODE>.json` | Assembly results for one state, every election on record (31 files). |
| `res/LS.json` | Lok Sabha results, 2009 to 2024. |
| `res/index.json` | The list of states, with the latest tally for each. |
| `tools/` | The scripts that built the files in `res/`. Kept for reference: they expect the source data in fixed folders and will need their paths changed before they run anywhere else. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

State codes are the usual two letters (`PB` Punjab, `UP` Uttar Pradesh, `TS` Telangana, and so on).

## Data and credits

- **Boundaries**: [DataMeet India community maps](https://github.com/datameet/maps), shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Assembly seats are from the 2008 delimitation file; Lok Sabha seats are from the 2019 file. Shapes were simplified and repaired for the web.
- **Results up to 2023**: TCPD Indian Elections Data v2.0, Trivedi Centre for Political Data, Ashoka University (Lok Dhaba), read from the copy in [albinpjames/Election-Statistics](https://github.com/albinpjames/Election-Statistics).
- **Results 2022 to 2026**: Election Commission of India results gathered by [thecont1/india-votes-data](https://github.com/thecont1/india-votes-data) (MIT licence).
- **Nine elections in 2023 and 2024** (Andhra Pradesh, Arunachal Pradesh, Chhattisgarh, Madhya Pradesh, Mizoram, Odisha, Rajasthan, Sikkim, Telangana): [TactualCoder24/janadesh](https://github.com/TactualCoder24/janadesh).

The Election-Statistics and janadesh repositories do not state a licence. The figures in them are official election results. If you plan to republish this data widely, check the terms of the original sources first.

## Known gaps

- Assam (2023) and Jammu & Kashmir (2022) were redrawn after the boundary files were made. Their maps show the older seats; results from the newer seats appear as a list.
- 24 city seats (20 in Gujarat, 4 in Madhya Pradesh) and Sikkim's Sangha seat have results but no outline on the map.
- By-elections after early 2023 are not included.
- Arunachal Pradesh and Sikkim 2024 have the winner and runner-up only.
- Ladakh is shown inside Jammu & Kashmir on the Lok Sabha map, as in the 2019 file.
- There is no census data (literacy, community mix and so on). Add your own through the Data step or the seat notes.
- The "what if" swing tool applies one uniform swing to every seat. Treat its output as a rough estimate.
