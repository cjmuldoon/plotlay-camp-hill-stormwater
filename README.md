# When does the pipe under a Camp Hill street run full?

A stormwater line in a small valley in Camp Hill, Brisbane, from Brisbane City Council's open data with its invert levels, run against the Bureau of Meteorology's design rainfalls for the spot: when the 600 mm pipe fills, how much water goes over the ground, and where that water goes. Then an illustrative yard showing what a solid fence across an overland flow path does, against a slatted one.

The showcase page: https://www.getplotlay.com/showcase/camp-hill-stormwater/

> **Indicative, from the inputs shown: not a drainage design and not a forecast.** We do not know what storm the council designed this line for. The storms are ours, from the Bureau's design rainfalls, picked to show the method. A drainage engineer designs drainage.

## The numbers

The run: 325 m from Pitney Street down to the big drain near Third Street, 375 mm at the top, 600 mm in the middle and 675 mm at the bottom. The 600 mm pipe `N19000107` falls 3.32% and takes 1,119 L/s running full (Manning, n 0.013). The ground above the pit at its top drains 6.47 ha.

| Storm (30 minutes, even rate) | Rain | Peak flow | The pipe | Over the ground |
|---|---|---|---|---|
| 50% AEP | 31.0 mm | 836 L/s | stays inside it | none |
| 10% AEP | 49.8 mm | 1,343 L/s | full after 8 min | about 292 m³ for 23 min |
| 2% AEP | 66.8 mm | 1,801 L/s | full after 6 min | about 975 m³ for 27 min |

The 10% AEP overflow, traced over the bare ground from the pit at the top of the 600 mm pipe, runs 148 m down the valley and gathers in the low ground by the big drain.

In the illustrative yard (made-up ground falling 1 in 50, a house and fences), a steel sheet side fence across the path holds the water back: it ponds 0.53 m deep and stands 0.46 m deep at the house wall, 0.31 m above a 150 mm floor step. The same fence as horizontal slats lets it pass.

![The 10% AEP burst against the 600 mm pipe](visuals/storm10_16x9.jpg)

## What is here

| Path | What it is |
|---|---|
| `data/bcc-stormwater-camp-hill.geojson` | The council's stormwater pipes (`DRAIN`), gullies and manholes round the valley, with their levels: `usil`, `dsil` (pipe inverts up and downstream), `ussl`, `dssl`, `sl`, `il`; 999 means no level. WGS 84 |
| `data/run.csv` | The run, pipe by pipe: diameter, length, inverts, grade, full capacity, cover |
| `data/storms.csv` | The three bursts against the 600 mm pipe |
| `data/overflow_path.geojson` | The 10% AEP overflow's path over the ground |
| `data/camp_hill_stormwater_wkt.csv` | The pipes, pits and the overflow path as a CSV with WKT, for Azure Maps in Power BI or Excel (key: `key`, the council's asset id) |
| `data/camp_hill_stormwater.topojson` | The same as TopoJSON |
| `data/numbers.json` | The inputs (catchment, runoff coefficient, time of concentration, rainfall depths) and the results |
| `visuals/` | The long section, the three hydrographs, the yard with a solid and a slatted fence, and the map, made in Plotlay |
| `scripts/check_numbers.py` | Recounts the capacities and the storms from `run.csv` and `numbers.json` with the standard library only, separately from Plotlay (the overflow volumes agree within 1%: it steps every second, Plotlay every minute) |
| `scripts/dem.py` | Reads ground heights for a box from Plotlay's terrain tiles (Terrarium-encoded WebP) |
| `scripts/catchment.py` | Traces the catchment above a point on those heights: hollows filled, then steepest descent |

In Power BI, load `camp_hill_stormwater_wkt.csv` into Azure Maps (or Icon Map): pipes and the path are lines and pits are points, which the Shape Map does not draw. `run.csv` joins on `asset` = `key`.

## How the numbers were made

- **Levels.** The council's pipe inverts, with a missing invert taken from the pit it starts or ends at. Two pipes in the run have no invert at one end anywhere in the files; they are left out of the capacities rather than guessed. Where the council gives no surface level, the ground is Geoscience Australia's 5 m LiDAR model.
- **Capacity.** Manning's formula for a round pipe running just full, n 0.013 for concrete. Inlet limits, losses at pits and water backing up from the big drain are not counted; all of them make a pipe surcharge sooner.
- **Rain.** The Bureau's 2016 design rainfall depths for the 30-minute duration at -27.4965, 153.0840 (grid cell -27.4875, 153.0875): 31.0 mm at 50% AEP, 49.8 mm at 10% AEP, 66.8 mm at 2% AEP, falling at an even rate. Real bursts peak harder inside the half hour.
- **Runoff.** The time-area method with a straight-line time-area diagram (Australian Rainfall and Runoff 2019, Book 5), runoff coefficient 0.75, time of concentration 10 minutes. The catchment is traced on the ground surface (6.47 ha, longest flow path about 397 m); the area the pipes actually collect from will differ.
- **Overflow path.** Steepest descent over the ground heights after hollows are filled (priority flood, Barnes, Lehman and Mulla 2014), filling low ground with the overflow volume as it goes. Houses and fences are not in it; the 5 m ground model smooths kerbs and garden walls.

## Sources and licences

- Stormwater pipes, gullies and manholes: [Brisbane City Council open data](https://data.brisbane.qld.gov.au/), CC BY 4.0 (datasets `stormwater-pipe-existing`, `stormwater-gully-existing`, `stormwater-manhole-existing`).
- Design rainfall depths: [2016 Design Rainfall IFD Data System](https://www.bom.gov.au/water/designRainfalls/revised-ifd/), © Commonwealth of Australia, Bureau of Meteorology. Quoted for this spot only; get the table for your own place from the Bureau.
- Ground: © Commonwealth of Australia (Geoscience Australia) 5 m LiDAR DEM, CC BY 4.0, via © Mapterhorn, through Plotlay's terrain tiles.
- Base map in the pictures: © OpenStreetMap contributors (ODbL), tiles Protomaps.
- Methods: Australian Rainfall and Runoff 2019 (Ball et al., Commonwealth of Australia, Geoscience Australia), Books 2, 5 and 9.

Our tables, shapes and pictures are CC BY 4.0 (`LICENSE-DATA`); the code is MIT (`LICENSE`). Independent work using open data, not endorsed by Brisbane City Council or the Bureau of Meteorology.
