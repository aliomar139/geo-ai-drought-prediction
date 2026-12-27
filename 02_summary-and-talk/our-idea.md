# How the paper links to our idea

> **In one line:** the paper gives us the forecasting engine for a crop drought warning, our 2022 check shows that its weather input matters more in a hotter, drier year, and the warning itself still has to be built.

---

## 1. Our idea

> **In one line:** AgriStress warns that a crop is heading for water stress before the field turns brown.

Our assigned topic is crop water stress and drought. We proposed **AgriStress**: combine satellite and weather data, flag stressed crops before their greenness drops, and make it work beyond the Bekaa.

A drought hurts a field in stages, roughly like this:

```mermaid
flowchart LR
    A["Little rain,<br/>hot days"] --> B["Soil<br/>dries out"] --> C["Plant saves water,<br/>leaves get hotter"] --> D["Leaves fade,<br/><b>NDVI drops</b>"] --> E["Lower<br/>yield"]
```

NDVI shows the damage late, at the fourth step. A map of today's NDVI is therefore a poor warning. A *forecast* of NDVI, driven by the weather at the first step, can point to the drop before it happens. That is where this paper comes in.

---

## 2. What the paper gives us, and what is missing

> **In one line:** the forecast is there; the word "drought" is not.

| AgriStress needs | Does the paper have it? | What is missing |
|---|---|---|
| Field-scale view | **Yes**, 20 m pixels | |
| Satellite + weather together | **Yes**, and weather improves all four models tested | |
| A look ahead | **Yes**, 100 days in 5-day steps, most accurate in the first 25 | It uses the weather that really happened, not a forecast |
| A "normal" to compare with | **Yes**, climatology | It is used only as a rival, never to flag stress |
| Crops only | **Partly**, cropland is one of 4 land covers | No crop types and no irrigation |
| Signs of stress before browning | **No** | No soil moisture, no leaf temperature |
| A stress alarm | **No** | The output is greenness. Nothing says "warning" |
| The Bekaa | **No**, Europe only | Other weather data, and tests in the new region |

---

## 3. What we already tested

> **In one line:** hiding the weather hurt the model much more in 2022 than in 2021, which is what you'd expect if it uses weather to follow dry spells.

The paper has no drought experiment, so Hadi ran one (task E1). The test set has the same 238 places in 2021 and 2022. 2022 was hotter in every season, and drier in spring and early summer: from May to July, the median place got 114 mm of rain instead of 181 mm.

We scored Contextformer on cropland with and without weather. This is how much weather adds to R²:

| Forecast period | 2021 | 2022 |
|---|---|---|
| March to May | 0.00 | **+0.11** |
| May to July | +0.03 | **+0.06** |
| July to September | 0.00 | **+0.07** |
| September to November | 0.00 | -0.02 |

![Rainfall, and cropland R² and bias with and without weather](../03_reproduction/figures/drought_cropland.png)

**How it supports our idea**

- Weather is worth most in the harder year. A system that watched only past images would have done worse exactly when a warning was needed.
- Places that lost more rain also tended to lose more cropland greenness (correlation 0.19 over all seasons, 0.43 from July to September).
- In those places, the model without weather shifted towards predicting too much green (0.35). With weather, that link is less than half as strong (0.15).

**What it does not show**

- It compares only two years, which also differ in crops and harvest dates. The result fits a drought effect but doesn't prove one.
- July to September 2022 was hotter but not drier than 2021, so heat or leftover dry soil may explain part of it.
- Autumn does not follow the pattern.
- Nothing here tests an alarm. We measured forecast accuracy.

**A trap we found on the way.** The published 2022 images carry a technical brightness offset that makes plants look less green. Left in, cropland NDVI in 2022 reads 0.30 to 0.35 in every season, which looks like a huge drought that never happened. We removed it before comparing the years. Any NDVI alarm would need the same check.

All numbers, methods and limits: [drought_check.md](../03_reproduction/findings/drought_check.md).

---

## 4. Turning the forecast into a warning

> **In one line:** compare the forecast with the normal year, and raise a flag when it falls well below.

This part is our proposal. We have not built or tested it.

```mermaid
flowchart TB
    S["Last 50 days of images"] --> M["Contextformer"]
    W["Weather, past and expected"] --> M
    M --> F["Forecast NDVI"]
    F --> G["Gap = forecast − normal"]
    N["Normal NDVI for this field and date<br/>(climatology)"] --> G
    G --> Q{"Well below normal<br/>on several dates?"}
    Q -- no --> OK["No flag"]
    Q -- yes --> R{"Would normal weather<br/>remove the gap?"}
    R -- yes --> D["<b>Flag: weather stress</b>"]
    R -- no --> O["Other cause:<br/>crop change, harvest, damage"]
```

**An example with invented numbers.** A wheat field normally has NDVI 0.70 in mid-May. The forecast says 0.52, so the gap is -0.18. We run the model again with average weather and it says 0.68. Most of the gap comes from the weather, so the field gets a stress flag, weeks ahead.

The second run is the useful trick. NDVI also falls when a farmer harvests or plants something else, and a plain "below normal" rule would call that a drought. Swapping the weather asks the model how much of the drop the weather explains. We would first have to check that the model gives sensible answers for weather that didn't happen.

---

## 5. What to do next, in order

> **In one line:** test the alarm on data we already have before going anywhere near the Bekaa.

| Step | What we would do | What we would learn | New data? |
|---|---|---|---|
| **1. Test the flag** | On cropland in 2021 and 2022, flag fields whose forecast is far below climatology. Count the hits and false alarms at 25 and 50 days | Can the model warn at all? | No, but climatology and forecasts both need the 2022 offset removed |
| **2. Swap the weather** | Rerun with average weather for the same dates | Can we separate drought from harvest? | No |
| **3. Use forecast weather** | Replace observed weather with an archived forecast | How much skill survives in real use? | Yes, for example ECMWF |
| **4. Add early signals** | Soil moisture or leaf temperature | Can we warn before NDVI reacts? | Yes, and the model needs retraining |
| **5. Move to the Bekaa** | Build new minicubes, replace the weather source, fine-tune | Does it transfer? | Yes |

Step 1 answers the most for the least work. Our 2022 check already ran the model on corrected images and cost about $0.31 on a rented GPU. Its climatology part still has to be redone on corrected cubes.

### Why the Bekaa comes last

- **Weather source.** E-OBS is a European product. A global one such as ERA5 would replace it, and the model has never seen its values, so it needs testing or fine-tuning first.
- **New places are harder.** Even inside Europe, the lead over climatology shrinks in unseen regions: R² 0.54 against 0.50.
- **Irrigation.** An irrigated field stays green without rain. The model isn't told which fields are irrigated and could raise false alarms there.
- **Dry summers are normal.** In the Bekaa almost no rain falls in summer, so a stress signal has to mean "drier than usual *here*". That needs a local climatology.

The minicube builder works anywhere on Earth, so making the images is the easier part.

---

## 6. What we can and can't claim

> **In one line:** say "a step towards a drought warning", not "a drought warning".

| We can say | We can't say |
|---|---|
| The paper forecasts how crops and other plants respond to weather | The paper predicts drought |
| From March to September, weather helped much more in 2022 than in 2021 | We proved that drought is the reason |
| The forecast can be the core of a stress warning | We built or tested a warning |
| The method could be moved to the Bekaa with new weather data | The published model works in Lebanon |

### Questions we should expect

- **"Your topic is water stress. Why a greenness paper?"** Stress ends up as lost greenness, and the model forecasts that loss from the weather that causes it. The code, weights and data are also public, so we could check it.
- **"NDVI reacts late. How is that an early warning?"** Today's NDVI is late. A forecast looks ahead, so it can show the drop first. Warning before the *plant* reacts would need soil moisture or leaf temperature.
- **"Did you test it on a drought?"** We compared a hotter year with a dry spring and early summer to the year before. Weather mattered more, but two years are not proof.
- **"What is your own contribution?"** The reproduction, the 2022 comparison, and the measured effect of the brightness offset on the published scores.
- **"Could a farmer use it tomorrow?"** No. It needs forecast weather, a tested alarm rule and data for the farmer's region.
