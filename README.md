# Ocean Dash Dev — parallel development install

This branch ships a separate Home Assistant dashboard integration for an existing, paired Ocean Pulse installation. Production remains in `ocean_pulse`; this development wrapper remains in `ocean_control_centre` and creates a dashboard titled **ocean-dash-dev** at `/ocean-dash-dev/vehicle`. No pairing code, account or second cloud client is needed.

The development card and editor have distinct custom-element names (`ocean-control-centre-dev` and `ocean-control-centre-dev-editor`), so production and development resources can be loaded together. Neither replaces the other's card class, resource or dashboard. Existing production pairing and config entries stay in place.

## Install or update

1. Keep your production Ocean Pulse installation installed and paired.
2. Add `https://github.com/jdebardi/homeassistant-ocean_pulse` as a custom **Integration** repository in HACS/Marketplace, or use its existing development repository entry.
3. Enable prereleases. Under **Menu → Install another version → Version**, choose **v1.5.1b2**, named Ocean Dash Dev. It must contain `ocean_control_centre`, not `ocean_pulse`. Do not install an integrated-production release into this separate development entry.
4. Install/update and restart Home Assistant. If this is a new development setup, add **Ocean Dash Dev** under **Settings → Devices & services → Add integration** and confirm its empty form.
5. Reload the browser after restarting HA. The dev resource and stylesheet URLs are versioned to pick up upgrades. Open **ocean-dash-dev** in the sidebar. The live development card is preinstalled. Choose the existing vehicle, adjust appearance/driving position and use the cog to edit settings.

The new dashboard uses its own ownership marker and never adopts an existing Ocean production dashboard. A previous development dashboard is preserved; remove that old dashboard manually if it is no longer needed. If the dev URL is occupied, a free suffix is used rather than overwriting another dashboard.

## Command confirmation

Prompts are on by default. The approval popup offers **Don’t show this again**, remembered for this card/browser when you select **Send command**. Cancel or Escape sends nothing and does not save an opt-out. Use **Confirm vehicle commands** in the card settings to suppress or restore prompts. The development preference is separate from the production card. Changes of vehicle/configuration cancel a pending approval; telemetry updates preserve the open dialog.

## Faster command feedback

After a vehicle command is submitted, the development card asks its admin-only `ocean_control_centre.command_refresh` service for 10-second HA refreshes for 120 seconds. It uses the existing production coordinator. If production already supports command polling, that native mechanism is used. A bounded fallback guard requests the same coordinator's normal refresh method, with one schedule per vehicle, no overlapping refresh requests and automatic cleanup on expiry/unload. Further commands extend the window. Disabled production polling is respected.

All command controls spin and wait up to 150 seconds for reported feedback. A temporary event bridge reads only seat/wheel values from the existing coordinator, so production v1.4.0 optimistic select/switch values do not prematurely confirm commands. The bounded refresh guard skips requests while native 10-second polling is active. A service submission still does not prove the car changed state, and the car's own cloud-check cadence is unchanged. A refresh-service error is reported separately and never retries a vehicle command. Using the development refresh service requires an HA administrator account.

## Development and release maintenance

`main` tracks the integrated production package. The current dashboard changes are also maintained on `feature/climate-controls-ha-units`. This branch is the retained parallel-install package. Carry frontend fixes into this branch while preserving its separate resource, integration and custom-element identities. Do not merge the development wrapper into the upstream production integration.

The Actions workflow validates HACS/Hassfest, tests and browser behaviour, then publishes explicitly requested `[prerelease]` commits on this branch. Bump the development manifest version for a new test release; do not move existing tags. Packages contain the wrapper only, never the production backend or pairing data.

```sh
npm ci
npm test
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m http.server 8766 --bind 127.0.0.1 --directory custom_components/ocean_control_centre/frontend
# Open http://127.0.0.1:8766/demo.html?ha=1
npm run test:browser
```

The preview is synthetic and cannot send real commands. Preserve [NOTICE](NOTICE), [LICENSE](LICENSE) and bundled model/renderer licences.

## v1.5.1b2 test scope

Use production **Ocean Pulse 1.5.0 or later** for the new climate controls. This dashboard wrapper uses the existing paired production entities; it does not install or update the production backend.

- Full-size seat icons open direct Off/Low/Medium/High choices in quick access and all four cabin seats. Lit waves show reported heat, and both views share pending feedback.
- One climate status/control tile in both locations: when off, choose a run time; when on, tap to stop. The last duration is offered first. The tile keeps its shape through pending states.
- Interactive A/C, Auto, Sync, recirculation, max defrost and centred steering-wheel heating, plus a fan icon with directly selectable speeds.
- Matching Climate setpoint layouts, with a compact shared Set action between them. Passenger adjustment remains hidden while read-only. Returning to the reported value removes Set, and editing never moves the surrounding cabin controls.
- Aligned icon/description/state rows, readable menu headings and 16px picker text.
- Journey distance, speed and efficiency consistently follow HA's configured distance system and number language; saved Last known readings remain identified.
- Bundled model v3.1.0 and the independent command-refresh guard are preserved, including refresh support for number entities.

This package contains only the independent dashboard wrapper. Production sensors, pairing and credentials remain in the production integration. Its trip-restoration/authentication fix requires the production integration update; it is not shipped by this wrapper. The preview and automated validation use synthetic data; real HA/car acceptance is for your test install.

UK installations use miles for road distances automatically while preserving metric climate readings. Set **Distance units** in the card settings to Automatic, Miles or Kilometres. Elsewhere Automatic follows HA’s distance units.
