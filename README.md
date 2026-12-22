# Can an AI agent defend its map?

I design GIS evaluation tasks where a correct-looking map can still contain wrong area totals or an incorrect spatial join. In this exercise an agent must summarize zoning and wildfire exposure for a fictional district. The evaluator recomputes the answer from the input cells.

The supplied answer scores 50/100. It counts a park pixel with missing fire data as exposed and omits the map source.

## Run the example

The example uses only the Python 3.11+ standard library. Run these commands from the repository root.

```sh
python score_map.py
python score_map.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](score_map.py) · [Tests](test_score_map.py)

## How it works

Each row describes the same cells in two layers. A null value in either layer excludes that cell from both denominators. Cell area equals the square of cell width divided by 10,000. Zone keys must match exactly. A tolerance of 0.005 ha accommodates rounding to two decimals.

| Check | Points | Evidence |
| --- | ---: | --- |
| Projection | 20 | Declared CRS |
| Area | 30 | Recomputed hectares in each zone |
| Exposure | 40 | Hectares where the fire flag is 1 |
| Map elements | 10 | Title, legend, scale and source |

Edit the submission to give the park one exposed hectare and add `source` to its layout list. A rerun should score 100.

## Interpretation and limits

The evaluator checks a structured summary. A reviewer still needs to open the exported map to assess legibility, layout and whether the declared elements are actually present. This original example contains no client prompts or deliverables.

Author · Cedric Singa
