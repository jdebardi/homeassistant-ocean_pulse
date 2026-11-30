# Parallel development package

- Separate ocean_control_centre component and resource, with Ocean Dash Dev integration name.
- Dashboard title and URL ocean-dash-dev; new dev ownership markers do not adopt production dashboards.
- Distinct custom card/editor names permit simultaneous production and development modules.
- Uses existing paired Ocean Pulse entities/coordinator only; no credentials, API client or pairing flow.
- Successful confirmed commands request a bounded 10-second/120-second refresh window; native production support is preferred, older production uses the same coordinator's refresh method.
- Lock/boot waits 150 seconds, helper failure never repeats a command, and windows expire or unload cleanly.
- Tests cover timing/extension, selected coordinator, overlap, unload, failed/accepted commands, map stability and production/development coexistence. Publication/CI verification is recorded in Actions.

- Command approval supports a card/browser opt-out and settings restore, with cancel/Escape/stale-target/telemetry regression coverage.
