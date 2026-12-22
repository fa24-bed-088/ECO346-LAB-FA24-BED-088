# ECO346 Lab Exam - FA24-BED-088

Focus country: Indonesia (row 88). Focus district: Sanghar (row 88). Changes: **W2** and **D1**.

Run: `python code/w2_robinson.py` and `python code/d1_domestic.py`
(needs pandas, numpy, geopandas, mapclassify, matplotlib, requests).

## W2: Robinson beside Equal Earth

![W2](figures/w2_equal_earth_vs_robinson.svg)

| Share of area, Antarctica excluded (%) | Equal Earth | Robinson |
|---|---|---|
| Africa | 22.2 | 19.2 |
| Europe | 17.1 | 20.7 |

Indonesia's area, Robinson / Equal Earth: **0.82**.

**Prediction and result.** My prediction was right: Africa's share fell from 22.2% to 19.2% and Indonesia looks smaller (ratio 0.82). I did not foresee the size of the shift: Europe rose from 17.1% to 20.7% and now looks larger than Africa, although Africa is really larger. The Chapter 7 idea is projection distortion. Robinson is a compromise projection, not equal-area, so it enlarges high latitudes relative to the tropics. A choropleth should therefore use an equal-area projection such as Equal Earth.

## D1: domestic beside foreign remittances

![D1](figures/d1_foreign_vs_domestic.svg)

| | Foreign | Domestic |
|---|---|---|
| Fisher-Jenks breaks (%) | 0, 2.75, 8.39, 15.84, 25.89, 37.68 | 0, 4.27, 12.28, 25.04, 40.44, 65.09 |
| Districts with share exactly zero | 43 | 27 |
| Sanghar share (%) | 0.00 | 4.22 |
| Sanghar class | 1 | 1 |

**Prediction and result.** My prediction was right: zero districts fell from 43 to 27 and Sanghar rose from 0.00% to 4.22%. What I missed is that Sanghar stays in class 1, because the first break also rose, from 2.75% to 4.27%. The Chapter 7 idea is classification: Fisher-Jenks takes its breaks from each variable's own distribution, so the same colour means different values on the two maps. Colours cannot be compared without reading both legends.
