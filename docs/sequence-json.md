# `sequence.json` — stack manifest (format `focus-stack-manifest`, version 1)

Focus Stack writes a `sequence.json` file into every stack folder, next to the images.
The images (RAW/JPEG) are never modified: all acquisition data lives in this file.
Next to it the app writes `sequence.txt`, a short human-readable summary in the app language,
generated from the manifest and rewritten with it. Programs should read only `sequence.json`.

## Rules

- **Atomic and incremental.** The file is rewritten after every shot (temporary file, then rename).
  If the acquisition stops, the file is still valid up to the last frame taken; `state` says why it ended.
- **Explicit units.** Positions in µm (`*_um`) and motor steps (`*_steps`) side by side, with
  `rail.um_per_step`. Times are ISO 8601 with milliseconds and time zone. Wavelengths in nm.
- **Missing ≠ none.** A missing key means *unknown / not specified*. `"filter": null` means
  *no filter fitted*; a missing `filter` key means *not specified*.
- **Optics profiles.** Optics, filter and illumination come from a named profile (app tab *Optics*),
  chosen in the *Stacking sequence* card; its name is in `optics_profile`. Without a profile the
  manifest has `"filter": null` and no `optics`, `illumination` or `optics_profile` keys. A profile
  may itself leave the filter *not specified*: then the `filter` key is missing.
- **Unknown keys must be preserved.** Readers should ignore keys they do not know and copy the whole
  manifest into exported metadata. `extra` is reserved for future or user data.
- **Versioning.** `format` + `version`. New optional keys may be added without changing `version`;
  `version` changes only if existing keys change meaning.

## z axis

`z_um` is the height of the focal plane relative to frame 0, **positive toward the objective**
(as in a height map). The sign comes from the *Toward the specimen* setting, so it is correct
whichever way the motor is mounted. `position_steps` is the absolute motor position.

`rail.position_feedback` is `"open_loop"`: the focuser has no encoder, so there is no measured
position (`z_measured_um` is never written). The app checks before every shot that the motor is
at the commanded position and has not been moved by the hardware buttons; if it was, the sequence
pauses and the shot is repeated from the correct position.

`rail.approach` is the direction in which every frame was reached (`toward_objective` or
`away_from_objective`); with backlash compensation (`backlash_overshoot_*`) the approach direction
is the same for all frames.

## Several shots per position

`sequence.shots_per_position` (default 1). Each frame has an `exposures` list (always a list, also
with a single shot). Files are named `<name>_0001.ext` with one shot per position and
`<name>_0001_1.ext`, `<name>_0001_2.ext`… with more. The fusion software is expected to average
(or sigma-clip) the exposures of one frame.

## Keys

| Key | Meaning |
|---|---|
| `format`, `version` | `"focus-stack-manifest"`, `1` |
| `software` | e.g. `"Focus Stack 1.0.8"` |
| `state` | `running`, `completed`, `interrupted` (by the user), `error` |
| `started`, `updated`, `finished` | ISO 8601; `finished` only when not `running` |
| `session_name` | name typed in the app |
| `z_axis` | `{unit: "um", origin: "first_frame", positive: "toward_objective"}` |
| `rail.model` | `myFocuserPro2`, `Ardufocus` or `Simulator` |
| `rail.firmware` | firmware version (and Focus Stack build) |
| `rail.um_per_step`, `rail.um_per_step_source` | `computed_from_mechanics` or `entered` |
| `rail.microstep` | microstep set in the firmware |
| `rail.backlash_overshoot_steps` / `_um` | overshoot used to always approach from the same side |
| `rail.settle_ms`, `rail.post_shot_ms` | wait after the move, pause after each shot |
| `sequence` | `start_steps`, `end_steps`, `step_steps`, `step_um`, `span_um`, `positions`, `shots_per_position`, `capture_mode` (`download`, `card`, `trigger`), `mirror_delay_ms`, `bulb_s` |
| `camera` | `model`, `iso`, `shutterspeed`, `aperture`, `imageformat` as read at the start (per-frame values are in the EXIF) |
| `optics` (microscope) | `objective`, `objective_magnification`, `intermediate` and `relay` (each `{name, magnification}`, only if specified: intermediate magnification changer such as an Optovar, and camera adapter / projection eyepiece), `magnification` (total on the sensor = objective × intermediate × relay, missing factors = 1), `na`, `immersion` (`air`, `water`, `oil`, `glycerol`, `silicone`), `sensor_pixel_um`, `pixel_size_um` + `pixel_size_source` (`calibrated` or `sensor_pixel / magnification`), `magnification_measured` (only with a calibrated `pixel_size_um`: sensor_pixel_um / pixel_size_um, the real magnification on the sensor; prefer it to `magnification`) |
| `optics.kind` | `microscope` or `macro` (photographic macro). Profiles saved before 1.1.0 are `microscope` |
| `optics` (macro) | `lens` (`{name, focal_length_mm, max_aperture, source}`; `source` = `lensfun`, `custom` (user's list), `focus_stack` (extra list) or absent when typed by hand), `lens_magnification` (reproduction ratio of the lens alone at the focus used; 0 = infinity), `extension_mm` (tubes / bellows), `closeup_lenses` (`[{name, diopters}]`), `f_number` (aperture set), `magnification` (on the sensor) + `magnification_source: "estimated_thin_lens"`, `effective_f_number` = N·(1 + m1), `na` = equivalent object-side NA m / (2 N (1 + m1)) + `na_source: "f_number_and_magnification"`, `sensor_pixel_um`, `pixel_size_um` + `pixel_size_source`, `magnification_measured` (as for the microscope). m1 = lens ratio + extension / focal length; m = m1 + ΣD/1000 · f · (1 + m1) |
| `filter` | absent, `null`, or `{name, type, center_nm, bandwidth_nm, edge_nm}`; `type` = `bandpass`, `longpass`, `shortpass`, `neutral_density`, `polarizer`, `other` |
| `illumination` | `{type, level_percent, color_temp_k}` (free text type; colour temperature in kelvin, e.g. 4000) |
| `notes` | free text |
| `optics_profile` | name of the optics profile used (absent = no profile) |
| `calibration` | calibration sets from the shared library chosen for this stack: `darks`, `flats`, `flat_darks`, each `{set, path, frames, created, iso, shutterspeed, aperture, …}` with `path` relative to the stack folder; see [calibration-json.md](calibration-json.md). Absent key = no suitable set |
| `sensor` | values of the camera's sensor profile at this stack's ISO (sensor analysis): `{profile, measured, iso, gain_e_adu, read_noise_e, full_well_e, dynamic_range_stops, reliable}`, `profile` relative to the stack folder; see [sensor-json.md](sensor-json.md). Absent key = no profile for this camera or ISO not measured |
| `exposure_check` | last light-exposure calculation (Calibration › Light exposure), only when this stack uses the same camera, ISO, aperture and shutter speed: `{measured, shutterspeed, iso, stat, percentile, target_pct, level_pct, linear, saturated_pixels, saturated_pct, channels: {R|G|B: {saturated_pixels, saturated_pct, max_pct}}, checks: [{kind, position_steps, shutter, stat, level_pct, saturated_pixels, saturated_pct}], note}`. Measured with fs-rawstat on the test shots before the stack, on the linear RAW values: levels in % between black level and sensor saturation; `saturated_*` are the pixels already clipped in the RAW at this shutter speed, at the worst checked focuser position (`kind`: `calc` = where the time was calculated, `verify` = further positions checked by the user, which can only shorten it). `stat`: `highlights` (99.5th percentile of the brightest channel), `p99_9`, `p99_99` or `mean`. `linear: false` = measured on a JPEG, values estimated. Absent key = no calculation with these settings since the app started |
| `frames[]` | `index` (0-based), `z_um`, `position_steps`, `temperature_c`, `exposures[]` |
| `frames[].exposures[]` | `repeat` (0-based), `time`, `files` (names relative to the folder; RAW+JPEG gives two; empty with `card`/`trigger` capture), `temperature_c` |
| `extra` | `{}` reserved |

With `card` or `trigger` capture the folder contains only `sequence.json`: the files stay on the
camera card and must be paired with the frames in shooting order.

## Example

```json
{
  "format": "focus-stack-manifest",
  "version": 1,
  "software": "Focus Stack 1.0.9",
  "state": "completed",
  "started": "2026-11-12T14:02:10.831+01:00",
  "updated": "2026-11-12T14:02:27.932+01:00",
  "finished": "2026-11-12T14:02:27.932+01:00",
  "session_name": "prova",
  "z_axis": { "unit": "um", "origin": "first_frame", "positive": "toward_objective" },
  "rail": { "model": "myFocuserPro2", "firmware": "330 build 3", "position_feedback": "open_loop",
            "settle_ms": 1500, "post_shot_ms": 500, "um_per_step": 0.0833,
            "um_per_step_source": "computed_from_mechanics", "microstep": 4,
            "backlash_overshoot_steps": 50, "backlash_overshoot_um": 4.165, "approach": "toward_objective" },
  "sequence": { "start_steps": 1000, "end_steps": 1200, "step_steps": 100, "positions": 3,
                "shots_per_position": 2, "capture_mode": "download", "mirror_delay_ms": 0,
                "return_to_start": true, "step_um": 8.33, "span_um": 16.66 },
  "camera": { "model": "Nikon DSC D5600", "iso": "100", "shutterspeed": "1/60", "imageformat": "NEF (Raw)" },
  "optics": { "objective": "Plan 10×/0,25", "objective_magnification": 10.0,
              "intermediate": { "name": "Optovar", "magnification": 1.6 },
              "relay": { "name": "T2 adapter", "magnification": 1.0 },
              "magnification": 16.0, "na": 0.25, "immersion": "air",
              "sensor_pixel_um": 3.9, "pixel_size_um": 0.24375, "pixel_size_source": "sensor_pixel / magnification" },
  "filter": { "name": "GFP", "type": "bandpass", "center_nm": 525.0, "bandwidth_nm": 50.0 },
  "illumination": { "type": "LED ring light", "level_percent": 60.0 },
  "optics_profile": "10× GFP",
  "frames": [
    { "index": 0, "z_um": 0.0, "position_steps": 1000, "temperature_c": 20.9,
      "exposures": [
        { "repeat": 0, "time": "2026-11-12T14:02:21.383+01:00", "files": ["prova_0001_1.NEF"], "temperature_c": 20.9 },
        { "repeat": 1, "time": "2026-11-12T14:02:22.004+01:00", "files": ["prova_0001_2.NEF"], "temperature_c": 20.9 }
      ] }
  ],
  "extra": {}
}
```
