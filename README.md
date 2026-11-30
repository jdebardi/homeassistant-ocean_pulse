# Ocean Dash Dev — parallel development install

This branch ships a separate Home Assistant dashboard integration for an existing, paired Ocean Pulse installation. Production remains in `ocean_pulse`; this development wrapper remains in `ocean_control_centre` and creates a dashboard titled **ocean-dash-dev** at `/ocean-dash-dev/vehicle`. No pairing code, account or second cloud client is needed.

The development card and editor have distinct custom-element names (`ocean-control-centre-dev` and `ocean-control-centre-dev-editor`), so production and development resources can be loaded together. Neither replaces the other's card class, resource or dashboard. Existing production pairing and config entries stay in place.

## Install or update

1. Keep your production Ocean Pulse installation installed and paired.
2. Add `https://github.com/jdebardi/homeassistant-ocean_pulse` as a custom **Integration** repository in HACS/Marketplace, or use its existing development repository entry.
3. Enable prereleases. Under **Menu → Install another version → Version**, choose **v1.2.6b14**, named Ocean Dash Dev. It must contain `ocean_control_centre`, not `ocean_pulse`. Do not install an integrated-production release into this separate development entry.
4. Install/update and restart Home Assistant. If this is a new development setup, add **Ocean Dash Dev** under **Settings → Devices & services → Add integration** and confirm its empty form.
5. Refresh the browser and open **ocean-dash-dev** in the sidebar. The live development card is preinstalled. Choose the existing vehicle, adjust appearance/driving position and use the cog to edit settings.

The new dashboard uses its own ownership marker and never adopts an existing Ocean production dashboard. A previous development dashboard is preserved; remove that old dashboard manually if it is no longer needed. If the dev URL is occupied, a free suffix is used rather than overwriting another dashboard.

## Command confirmation

Prompts are on by default. The approval popup offers **Don’t show this again**, remembered for this card/browser when you select **Send command**. Cancel or Escape sends nothing and does not save an opt-out. Use **Confirm vehicle commands** in the card settings to suppress or restore prompts. The development preference is separate from the production card. Changes of vehicle/configuration cancel a pending approval; telemetry updates preserve the open dialog.

## Faster command feedback

After a vehicle command is submitted, the development card asks its admin-only `ocean_control_centre.command_refresh` service for 10-second HA refreshes for 120 seconds. It uses the existing production coordinator. If production already supports command polling, that native mechanism is used. Otherwise, a bounded refresh window requests the same coordinator's normal refresh method, with one schedule per vehicle, no overlapping refresh requests and automatic cleanup on expiry/unload. Further commands extend the window. Disabled production polling is respected.

Lock and boot confirmation wait up to 150 seconds. A service submission still does not prove the car changed state, and the car's own cloud-check cadence is unchanged. A refresh-service error is reported separately and never retries a vehicle command. Using the development refresh service requires an HA administrator account.

## Development and release maintenance

`main` tracks the current integrated production code plus the command-polling change. This branch is the retained parallel-install package. Carry frontend fixes into this branch while preserving its separate resource, integration and custom-element identities. Do not merge the development wrapper into the upstream production integration.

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
