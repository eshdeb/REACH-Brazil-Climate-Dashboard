# REACH Brazil — Climate Exposure, Hazard Characterisation and STELLA Input Explorer

**Study areas:** Recife and Palmares, Pernambuco, Brazil  
**Purpose:** Climate-resilient maternal and child health services | System dynamics modelling (SDM), agent-based modelling (ABM) and hybrid simulation  
**Prepared by:** Dr Sisay E. Debele, REACH programme

## 1. What is this platform for?

This dashboard brings together historical reference weather, climate projections, climate extremes and daily hazard-exposure indicators for Recife and Palmares. It allows researchers to inspect figures and numerical results, select climate periods and variables, and download consistent input files for STELLA or another simulation platform. Climate processing is performed outside the health-system model so the same dated weather sequence can be used by the SDM and ABM.

The database contains **42 daily climate trajectories and 1,786,032 daily records**: two historical reference series, 20 individual-GCM trajectories and 20 observation-anchored trajectories. It also contains scientific figures, climate model evaluation, annual and monthly climate indices, event catalogues, extreme rainfall statistics, return levels, uncertainty estimates and quality-assurance records. Scenario trajectories share some historical data; these records are not independent observations or distinct disasters.

The platform distinguishes three hazard matrices: **rainfall-related flood potential, heatwaves and compound/multi-hazard exposure**. Physical flood inundation, infrastructure damage and health-service impacts are separate quantities requiring independent evidence. The current release provides rainfall proxies, not validated flood-depth or damage estimates.

## 2. Data sources and processing

| Dataset / method | What it provides | How it is used |
|---|---|---|
| CHIRPS daily rainfall (`UCSB-CHG/CHIRPS/DAILY`) | Gridded precipitation estimates combining satellite and station information | Historical rainfall, wet days, rainfall episodes, annual maxima and POT analysis |
| ERA5-Land daily aggregates (`ECMWF/ERA5_LAND/DAILY_AGGR`) | Gridded reanalysis of near-surface weather, including temperature and supporting meteorology | Historical temperature, humidity, radiation, wind and heatwave exposure |
| NASA NEX-GDDP-CMIP6 (`NASA/GDDP-CMIP6`) | Downscaled daily global climate model (GCM) data | Modelled historical climate and SSP2-4.5 / SSP5-8.5 projections |
| Google Earth Engine (GEE) | Geospatial data extraction and processing platform; not a probability distribution | Extracts climate data for municipality boundaries and native climate grids |
| INMET/INPE, 24 August 2021 | Brazilian meteorological heatwave definition | Primary Brazil-specific heatwave indicator |
| Python | Processing, diagnostics, statistical analysis and file generation | Builds the daily exposure matrices, indices, event catalogues and visualisations |

CHIRPS and ERA5-Land are gridded reference products, not direct measurements at each health facility or weather station. The archived processing uses native-grid spatial intersections and land-mask checks, with units, daily calendars and municipality-specific aggregation. Missing coastal coverage in Recife is documented; it must not be treated as complete spatial coverage.

Twelve candidate CMIP6 models were screened separately for each municipality using annual rainfall and temperature errors, wet-day frequency error and upper daily rainfall error. Five were retained per municipality. Quantile delta mapping (QDM) is the documented bias-adjustment method, calibrated using 1981–2000; additional historical diagnostics use 2001–2014, including leave-one-year-out tests with 13 other years in each fold. This is historical diagnostic evidence, not independent future validation. Bias correction does not guarantee improved rainfall extremes or local impacts.

| Recife | Palmares |
|---|---|
| ACCESS-CM2 | GFDL-ESM4 |
| CNRM-CM6-1 | ACCESS-CM2 |
| GFDL-ESM4 | MRI-ESM2-0 |
| INM-CM4-8 | ACCESS-ESM1-5 |
| MPI-ESM1-2-LR | NorESM2-MM |

Individual GCM daily sequences are retained. The five-model median and P10–P90 spread summarise projections; they are not 95% confidence intervals or physical daily event sequences.

## 3. Climate periods and scenarios

| Period | Years | Meaning |
|---|---|---|
| Historical reference display | 1981–2023 | Reference weather used in selected figures |
| Full historical reference | 1981–2025 | CHIRPS rainfall and ERA5-Land meteorology |
| CMIP6 historical | 1981–2014 | Modelled past climate, not observed weather |
| Initial calibration | 1981–2000 | Bias-adjustment training period |
| Historical diagnostic window | 2001–2014 | Historical skill assessment / leave-one-year-out diagnostics |
| Reference baseline | 1995–2014 | Climate-change comparison and primary INMET-aligned municipal heatwave climatology |
| Near future | 2021–2040 | SSP climate projections |
| Mid future | 2041–2060 | SSP climate projections |
| Additional future window | 2061–2080 | Optional continuous simulation window |
| Far future | 2081–2100 | SSP climate projections |
| Full GCM trajectory | 1981–2100 | Historical model segment followed by scenario projections |

**Climate pathways:** SSP2-4.5 is an intermediate emissions/forcing pathway; SSP5-8.5 is a very high emissions/forcing pathway. These are conditional scenarios, not forecasts of a particular future day.

Choose the appropriate trajectory:

- `historical_reference`: gridded reference weather, 1981–2025; suitable for historical hindcast forcing.
- `ssp245` / `ssp585`: individual GCM historical data through 2014 and scenario projections from 2015 to 2100; use these for climate-change and future-period analysis.
- `ssp245_observation_anchored` / `ssp585_observation_anchored`: reference weather through 2025, joined to a GCM projection from 2026. Useful for continuous simulations that begin with historical reference weather. Do not fit a single extreme-value distribution across the source transition or assume a physical event crosses it.

Custom dates can be selected within each trajectory. The archived comparative pixel heatwave analysis has a separate 1980–2010 threshold baseline and 1980–2024 assessment period; archived GCM T90 proxies use 1981–2010. These should not be confused with the 1995–2014 baseline.

## 4. Hazard characterisation methods

| Method | Plain-language explanation | Outputs / use |
|---|---|---|
| Continuous climate exposure | Retains the actual daily order of weather, including non-extreme days | Daily forcing, seasonality and repeated stress |
| Event-based analysis | Groups qualifying days into episodes | Start/end, peak, duration, cumulative exposure and event IDs |
| ETCCDI-style indices | Summarises temperature and rainfall extremes using defined thresholds | Annual/monthly heat, wet/dry and rainfall intensity indicators |
| INMET/INPE heatwaves | At least five consecutive days with Tmax at least 5°C above the corresponding climatological mean | Primary Brazil heatwave flags, duration, anomaly and event counts |
| Comparative T90 heatwaves | Archived local 90th-percentile, three-day daytime/night-time heatwave definitions | Brazil–Zambia comparisons and sensitivity analysis |
| Annual block maxima (BM) | Selects the largest 1-day or rolling 5-day rainfall in each year | GEV, Gumbel, Gamma and Lognormal fits |
| Peaks over threshold (POT) | Selects independent rainfall peaks above a high threshold, grouping related exceedances into storms | GPD and Exponential fits; q95/q97/q98 and declustering sensitivity |
| Return-period analysis | Estimates the magnitude of rare rainfall events from fitted distributions | 2, 5, 10, 20, 25, 50 and 100-year rainfall return levels |
| Compound / multi-hazard | Identifies same-day or sequential heat and rainfall-event membership | Overlap, lag, event duration and empirical joint frequency |

**GEV** = Generalised Extreme Value distribution; **GPD** = Generalised Pareto distribution; **POT** = Peaks Over Threshold. GEE is Google Earth Engine. Potential evapotranspiration (PET) is not supplied in this release.

The primary heatwave implementation uses a fixed 1995–2014 municipality-specific mean Tmax climatology for each calendar day, smoothed with a cyclic 31-day window, with 29 February interpolated. The reference plus 5°C is the daily threshold. A run of five or more qualifying days is flagged retrospectively, including its first four days. The INMET/INPE note provides the anomaly and duration rule, but not these specific baseline/smoothing choices. They are REACH implementation assumptions. A municipal average can miss local heatwaves; continuous heat exposure remains relevant even on days with no qualifying heatwave.

For EVT, 1-day and 5-day rainfall are analysed separately. Compare distributions using AICc on the **same sample**, Q–Q plots, tail stability and threshold/declustering sensitivity. AICc is not a measure of physical flood risk. A 10-year rainfall return level has approximately a 10% annual exceedance probability under the assumed stationary model; it does not mean a flood happens every ten years. The archived historical analysis includes bootstrap confidence intervals and quality flags; newly fitted dashboard curves are exploratory point estimates without confidence intervals. Return levels exceeding the available record require particular caution. They are not daily design-storm sequences, flood depths or damage fractions.

## 5. Daily data dictionary — the three STELLA input matrices

All exported matrices use short variable names, consistent units and the same simulation calendar. `Time` is the first column of every model-input CSV. The first selected day is numbered 0 or 1 according to the export setting, followed by one increment per day. Calendar dates and original source segments are retained in `date_map.csv`.

**Reading flags and IDs:** a binary flag of 1 means a qualifying condition is active; 0 means inactive where the condition is known. A blank means unknown/not available (or not applicable, as specified), not zero. Event IDs identify episodes within the selected trajectory and event type; 0 means inactive. IDs are categorical identifiers, not physical intensity. Event-day fields count elapsed days, with 0 when inactive. Do not sum or interpolate event IDs.

### A. Rainfall-related flood potential — `flood_rain_proxy.csv`

| Column | Unit | Meaning / application |
|---|---|---|
| `Time` | day | Simulation day |
| `rain_mm` | mm/day | Daily precipitation; meteorological forcing |
| `rain5_mm` | mm | Total rainfall over the current and previous four days |
| `rain7_mm` | mm | Rainfall accumulated over the seven days before the current day; antecedent wetness proxy, not soil moisture |
| `rain_flag` | 0/1 | Day belongs to an archived independent rainfall event; not a flood indicator |
| `rain_event` | ID | Dashboard ID for contiguous rainfall-event membership |
| `rain_day` | days | Elapsed day in the contiguous rainfall episode |

**SDM use:** rainfall and its persistence can drive a separately calibrated hydrological/access stress function. Actual road closures, asset damage, power loss and flood recovery must use independently supported exposure and vulnerability relationships. Do not treat rainfall in mm as flood depth in metres.

### B. Heatwave exposure — `heatwave.csv`

| Column | Unit | Meaning / application |
|---|---|---|
| `Time` | day | Shared simulation day |
| `tmax_c` | °C | Daily maximum near-surface air temperature |
| `tmin_c` | °C | Daily minimum temperature; night-time heat context |
| `tmean_c` | °C | Daily mean temperature |
| `rh_pct` | % | Relative humidity |
| `solar_wm2` | W/m² | Archived surface radiation |
| `wind_ms` | m/s | Archived wind speed at 10 m |
| `heat_ref_c` | °C | Local seasonal mean daily Tmax (1995–2014) |
| `heat_thr_c` | °C | Heatwave threshold: `heat_ref_c + 5` |
| `heat_anom_c` | °C | Daily Tmax minus seasonal reference |
| `inmet_hit` | 0/1 | Individual day reaches +5°C anomaly, even if no five-day event forms |
| `inmet_flag` | 0/1 | Day belongs to a qualifying INMET-aligned heatwave |
| `inmet_event` | ID | INMET-aligned event identifier within trajectory |
| `inmet_day` | days | Elapsed day of the INMET-aligned event |
| `inmet_excess_c` | °C | Excess above the +5°C threshold on qualifying event days |
| `t90_day` | 0/1 | Archived comparative daytime T90 heatwave membership |
| `t90_night` | 0/1 | Archived comparative night-time T90 heatwave membership |
| `t90_both` | 0/1 | Archived comparative simultaneous day/night heatwave membership |
| `heat_flag` | 0/1 | Heatwave definition selected in the dashboard (INMET or one T90 class) |
| `heat_event` | ID | Contiguous episode ID for the selected heat definition |
| `heat_day` | days | Elapsed day of that selected heat episode |

**SDM use:** continuous temperature, humidity, heat intensity and duration can inform locally supported workforce, cooling, electricity, cold-chain or service-demand response functions. A heatwave flag does not itself specify a percentage reduction in staff productivity. Avoid applying both INMET and T90 as duplicate penalties for the same heat exposure.

### C. Compound and multi-hazard exposure — `compound_multi.csv`

| Column | Unit | Meaning / application |
|---|---|---|
| `Time` | day | Shared simulation day |
| `joint_flag` | 0/1 | Selected heatwave and rainfall event are active on the same day |
| `multi_flag` | 0/1 | At least one of the two selected hazards is active |
| `seq_flag` | 0/1 | A second hazard is active within the selected lag after the opposite episode ends; excludes simultaneous days |
| `lag_days` | days | Days since the preceding opposite hazard ended; blank outside sequential exposure |
| `heat_after_rain` | 0/1 | Heat follows a rainfall episode within the selected lag |
| `rain_after_heat` | 0/1 | Rainfall follows a heat episode within the selected lag |
| `joint_event` | ID | Contiguous same-day compound episode ID |
| `joint_day` | days | Elapsed day in the same-day compound episode |
| `seq_event` | ID | Contiguous sequential candidate episode ID |
| `seq_day` | days | Elapsed day in the sequential candidate episode |

The lag is configurable from 0 to 30 days (default 7); it is a sensitivity assumption, not a calibrated recovery period. The present compound matrix describes heat–rainfall co-exposure, not verified heat–flood impacts. Joint frequency is descriptive, not a copula-based joint return period. Multiple hazards do not automatically imply a synergistic effect.

**SDM use:** combine the selected exposure calendars with independently calibrated resource depletion, backlog and recovery mechanisms. Sequential hazards may occur before recovery, but recovery duration and additional interaction effects must be calculated in the health-system model, not assumed from the hazard flag. Avoid double-counting losses from individual and combined mechanisms.

### Fields reserved for future physical flood data or scientific review

| Column | Unit | Status |
|---|---|---|
| `flood_flag` | 0/1 | Verified inundation occurrence; unavailable |
| `flood_depth_m` | m | Verified inundation depth; unavailable |
| `flood_area_m2` | m² | Verified inundation extent; unavailable |
| `flood_heat_flag` | 0/1 | Verified flood–heat co-exposure; unavailable |
| `wbgt_c` | °C | Archived wet-bulb globe temperature; diagnostic only, extrapolation requires review |
| `loss_light` | fraction | Archived light-work loss estimate; uncalibrated |
| `loss_mod` | fraction | Archived moderate-work loss estimate; uncalibrated |
| `loss_high` | fraction | Archived high-work loss estimate; uncalibrated |
| `chw_loss` | fraction | Archived assumed community health worker capacity loss; uncalibrated |

These fields are excluded from candidate STELLA import matrices. The unavailable flood fields are retained separately to make missing evidence explicit.

## 6. Calculated climate indices (ETCCDI-style and REACH indicators)

Select and download the required indices from the dashboard. The export contains `period` (year or month), `complete_period` (whether all dates in that period are selected), `days` (number of selected days), and the chosen index columns.

| Index / column | Unit | Meaning |
|---|---|---|
| `TXx`, `TXn` | °C | Highest / lowest daily maximum temperature in period |
| `TNx`, `TNn` | °C | Highest / lowest daily minimum temperature in period |
| `DTR` | °C | Mean daily maximum-minus-minimum temperature |
| `SU25`, `TR20` | days | Tmax >25°C / Tmin >20°C |
| `FD`, `ID` | days | Tmin <0°C / Tmax <0°C |
| `TX90p`, `TN90p` | % | Days / nights above calendar-day 90th percentile |
| `TX10p`, `TN10p` | % | Days / nights below calendar-day 10th percentile |
| `WSDI`, `CSDI` | days | Days in warm / cold spells of at least six consecutive threshold-exceeding days |
| `RX1day`, `RX5day` | mm | Maximum one-day / rolling five-day rainfall in period |
| `R10mm`, `R20mm`, `R50mm` | days | Number of days with rainfall ≥10, ≥20 or ≥50 mm |
| `PRCPTOT` | mm | Total precipitation on wet days (≥1 mm) |
| `SDII` | mm/wet day | Mean rainfall on wet days |
| `CDD`, `CWD` | days | Longest consecutive dry (<1 mm) / wet (≥1 mm) spell |
| `R95p`, `R99p` | mm | Total rainfall above historical wet-day 95th / 99th percentile |
| `INMET_days`, `INMET_events` | days / events | Days in qualifying INMET-aligned events / event starts in period |
| `heat_days`, `rain_days` | days | Days active under selected heat / rainfall-event definition |
| `joint_days`, `sequential_days`, `multi_days` | days | Same-day joint, sequential and either-hazard exposure days |

The dashboard uses a fixed 1995–2014 reference, five-day calendar-day windows for temperature percentiles and no in-base bootstrap. These are exploratory ETCCDI-style outputs, not certified Climdex products. CDD/CWD reset per aggregation period, RX5day uses windows within each period, and spells at selection boundaries may be truncated. Monthly spell contributions are not standard annual WSDI/CSDI values. Do not import annual or monthly totals as daily values. They can support scenario selection, calibration and sensitivity analysis.

## 7. Event, extreme-value and supporting scientific files

| File / download | Contents and interpretation |
|---|---|
| `selected_daily_review.csv` | `date`, `source` and selected daily variables; for visual and numerical inspection |
| `event_catalog.csv` | `hazard`, `event_id`, `start`, `end`, `days_in_window`, `starts_before_window`, `peak_tmax_c`, `peak_rain_mm`, `total_rain_mm`, `max_heat_anom_c`, `verified_flood`. Dates and peaks refer to the selected window; flood confirmation is missing. |
| EVT `sample.csv` | BM: `year`, `peak_date`, `peak_mm`; POT: `start`, `end`, `peak_date`, `peak_mm`, `duration_days`, `exceedance_mm` |
| EVT `fits.csv` | `distribution`, `AICc`, `n` (sample size), `threshold_mm` (POT), `endpoint_warning` (unstable GEV tail flag) |
| EVT `levels.csv` | `distribution`, `return_period_years`, `return_level_mm`, `record_years`, `long_extrapolation`, `endpoint_warning` |
| EVT `qq.csv` | `distribution`, `theoretical`, `observed`: theoretical and sampled quantiles, in mm (POT excess or BM magnitude) |
| `selected_variables.csv` | `name`, `unit`, `group`, `description`: dictionary for the selected matrix columns |
| `date_map.csv` | `Time`, `date`, `source_segment`: exact mapping from model time to calendar and data provenance |
| `scenario.json` | Trajectory, date range, time origin, heat definition, lag, shock and intervention labels, missing counts and QA |
| `verified_flood_missing.csv` | Missing physical flood indicators; not an import file |

The **Archived evidence** tab also exposes original model-screening tables, goodness-of-fit and Taylor diagnostics, leave-one-year-out metrics, rainfall reference comparisons, POT sensitivity, historical return levels with bootstrap intervals, annual indices, future GCM summaries, pixel heatwave indicators, spatial coverage, event registers and QA. The **Figures** tab provides scientific plots and the stakeholder factsheet.

Key archived statistics: `bias` is systematic error; `MAE` is mean absolute error; `RMSE` is root mean square error; `r` is correlation; `r2` is squared correlation; `NSE` and `KGE` are model performance measures; `pbias_pct` is percentage bias. Lower MAE/RMSE usually indicates closer agreement, but high seasonal correlation does not establish skill for rare extremes. `lower_95pct_bootstrap_mm` and `upper_95pct_bootstrap_mm` are estimated historical return-level confidence limits. Check `CI_usable_80pct_bootstrap_success`, `tail_review_status` and extrapolation flags before use. `model_p10`/`model_p90` are intermodel spread, not confidence limits.

The original archived daily files retain long-form source fields, including `pr_mm_day` (rainfall), `rx1day_rolling_mm` (one-day rainfall), `rx5day_rolling_mm` (five-day total), `antecedent7_mm` (previous seven days), `day_heatwave_flag`, `night_heatwave_flag`, `daynight_heatwave_flag`, `rain_event_id`, `heat_event_id`, `heat_rain_overlap_candidate`, `rain_potential_only`, `flood_verified`, `flood_depth_m`, `flood_extent_m2`, `flood_evidence_id`, `wbgt_day_c` and workforce-loss fields. Identity/provenance fields (`country`, `district`, `location_id`, `date`, `scenario`, `gcm_id`, `ensemble_member`, `method_version`, `event_id`, `source_segment`, `qa_status`) describe location, date, model, method, event and quality status. Use the shorter dashboard export columns for new STELLA integration, not unreviewed raw fields. Duplicate `source_calendar_interpolated` flags in 20 observation-anchored tracks conflict and are omitted from compact exports.

## 8. How to use the dashboard and STELLA inputs

1. Open the dashboard; select **Recife or Palmares**, the climate trajectory (reference, individual GCM or observation-anchored), SSP and climate dates.
2. Select the heatwave definition and sequential-event lag. Click **Apply & review**.
3. In **Daily & matrices**, choose individual variables or **All three matrices**. Plot the variables, check values, missing counts and the calendar, and compare with the factsheet and archived figures.
4. Use **ETCCDI indices**, **Event catalogue** and **GEV / POT** to review specific hazard characteristics. Download the supporting statistics separately if required.
5. Click **Download three STELLA matrices**. Extract the ZIP; read `selected_variables.csv`, `date_map.csv` and `scenario.json`.
6. Import **either** the combined `climate_all.csv` **or** the three separate matrices, not both. An unselected group contains only `Time`. Use a single consistent time origin and time unit (day). The date map, event summaries, missing-flood file and return-level tables are not ordinary daily STELLA import files.
7. Check that the CSV headers match the exact target model variables, units and module scope. Confirm simulation start/stop, DT, data interpolation and handling of blanks. Binary flags require discrete or otherwise appropriate interpolation; do not linearly interpolate event IDs. Test a short historical period before running longer scenarios.
8. Apply calibrated hazard–impact equations and intervention switches inside STELLA. Compare a matched no-shock reference with heat, rainfall/flood and combined-shock scenarios, with and without interventions, while retaining the same climate trajectory. No-shock means disabling the selected hazard-impact pathways, not setting all weather to zero.

The dashboard currently records experiment and intervention labels in metadata; these selections do **not** activate STELLA equations, modify climate data or run a health-system simulation. The model-specific variable mapping must be approved before use.

### How exposure can feed the SDM

| Exposure input | Potential model pathway (requires evidence and calibration) |
|---|---|
| Rainfall / verified inundation | Road accessibility, facility functionality, electricity disruption, resupply and repair |
| Temperature and heat persistence | Staff capacity, cooling needs, cold-chain risk, workload and service demand |
| Compound / sequential exposure | Concurrent resource constraints, backlog accumulation and incomplete recovery |
| Interventions | Preparedness, alternative transport, staffing, infrastructure adaptation or supplies |

These are proposed causal pathways, not estimated impact equations. The SDM represents resources, service capacity and recovery; an ABM can use the same calendar for travel, care-seeking and facility choice. In a hybrid run, avoid counting the same service-capacity loss twice.

### Programmatic model mapping (local only)

`bind_stella.py` inspects an existing STMX/XMILE model and suggests normalised-name matches without modifying the model. In the extracted dashboard directory:

```powershell
python bind_stella.py "D:\path\model.stmx" "D:\path\REACH_selected_STELLA_matrices.zip"
```

Review exact target names, units and scope. Create an approved JSON mapping (example only; replace the target with the actual model variable name):

```json
{"rain_mm": "Exact existing rainfall variable name"}
```

Then generate a mapped CSV:

```powershell
python bind_stella.py "D:\path\model.stmx" "D:\path\REACH_selected_STELLA_matrices.zip" --mapping approved_mapping.json --out STELLA_bound.csv
```

This renames selected input columns; it does not alter model equations, create interface objects or execute STELLA. Hosted model-file upload is intentionally disabled to protect confidential model files.

## 9. Quality assurance and appropriate interpretation

All 42 trajectory date joins and core climate values were checked against the archives. Daily calendar continuity, non-negative precipitation, temperature ordering and completeness of core variables passed the numerical checks. Scientific limitations remain:

- Independent station validation and Recife coastal spatial representativeness (about 65.3% ERA5-Land spatial support) require review.
- Historical bias correction did not improve every rainfall measure; future rainfall extremes and return levels remain conditional and provisional.
- Municipality-average INMET-aligned historical flags do not establish the absence of local heatwaves. Pixel-level INMET recalculation remains outstanding; archived pixel T90 indicators are distinct.
- No verified inundation/depth/road/facility exposure or calibrated workforce response is supplied. Missing values must remain missing, not be filled with zero.
- No validated joint flood–heat return periods, copula fits or cascading health-system impact functions are supplied.
- Actual target-model binding, Windows browser use and live hosting require testing. Numerical QA is not external scientific validation.

Use the dashboard as a scientific review and candidate-input preparation tool, not an operational flood/heat warning system or a validated health-impact prediction model.

## 10. Running and maintaining the dashboard

The dashboard requires a Python backend; **GitHub Pages alone cannot execute it**. The GitHub repository contains code, split archives, figures, factsheet and deployment configuration. `restore_data.py` reconstructs the data with SHA-256 checks. Reconstructed archives are intentionally excluded by `.gitignore`.

**Local:** extract the package and run `python -m pip install -r requirements.txt`, `python restore_data.py`, then `python app.py`. Windows users can use `START_DASHBOARD.bat` after restoring the data. Open `http://127.0.0.1:8765`. No climate redownload is necessary. `test_dashboard.py` repeats the QA tests.

**Hosted review:** after project approval for external hosting, connect the private repository to an approved Python web service (the package includes `render.yaml` for Render). Build command: `pip install -r requirements.txt`; start command: `python cloud_start.py`; health check: `/healthz`. Set `DASHBOARD_USER`, a unique `DASHBOARD_PASSWORD` of at least 16 characters, and `PYTHON_VERSION=3.12.8` in host settings. Do not commit credentials. Share only the deployed HTTPS link and credentials separately with authorised reviewers. Free hosting may sleep or have memory limits. Keep unpublished research data private and follow REACH/LSHTM data governance.

## 11. Data provenance and references

- [CHIRPS — Climate Hazards Center](https://www.chc.ucsb.edu/data/chirps).
- [ERA5-Land — Copernicus Climate Data Store](https://cds.climate.copernicus.eu/).
- [NASA NEX-GDDP-CMIP6 — Google Earth Engine catalogue](https://developers.google.com/earth-engine/datasets/catalog/NASA_GDDP-CMIP6).
- INMET and INPE (24 August 2021). *Onda de Calor persiste e avança ainda mais sobre o Brasil*, p. 1. Technical note provided by the Brazil team; [INMET](https://portal.inmet.gov.br/).
- [Climdex — Climate extremes indices](https://www.climdex.org/learn/indices/).
- [IPCC AR6 Working Group I](https://www.ipcc.ch/report/ar6/wg1/), climate projection reference windows and scenarios.
- [STELLA import/export file guidance](https://www.iseesystems.com/resources/help/v4/Content/03-BuildingModels/Importing_and_Exporting_Data/Creating_import_and_export_files.htm).
- REACH Brazil stakeholder climate factsheet (V05), original V04.8 climate result archive and V03 INMET recalculation archive: see `data/` and the archived configuration, metadata and QA registers for exact provenance and scientific qualifications.

For research use within the REACH programme. External redistribution and reuse are subject to project approval and the applicable source-data terms.
