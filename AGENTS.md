# Ocean Dash Dev contributor instructions

This branch is deliberately a parallel-install development wrapper. Ship only custom_components/ocean_control_centre; never replace the paired production ocean_pulse component or store/copy car credentials. Read README.md before changing installation, command refresh or releases. User authorisation for the current task remains valid; do not request it again merely because this file mentions publishing or cleanup.

Keep the dashboard title/URL ocean-dash-dev, separate dev dashboard ownership markers, resource URL /ocean_control_centre/ocean-control-centre.js, card type custom:ocean-control-centre-dev and editor ocean-control-centre-dev-editor. They must coexist with the loaded production card. Preserve dashboard edits, deletion and occupied paths. Never adopt a production dashboard.

Refresh windows borrow the production coordinator and do not create another API client. Use native command polling when available, otherwise a bounded 10-second/120-second refresh window. Preserve admin service checks, exact entity/config-entry resolution, disabled polling, overlap protection and unload/expiry cleanup. Never resend a vehicle command because refresh fails. Keep approval enabled by default while honouring the user’s explicit opt-out/restore preference; cancellation must never submit or save an opt-out. Real car commands and live HA installation/restart require explicit user authorisation.

Use npm test, Python unittest discovery and the desktop/tablet/mobile browser suite. Preview/server port is 8766. Test with synthetic data; browser coverage must retain production/development custom-element coexistence and map lifecycle/camera/scroll checks. Preserve the pinned model, renderer and all licences. Do not claim live-car acceptance from the preview.

Release only when requested: bump the wrapper manifest version and use this branch's checks-gated [prerelease] workflow. Keep existing tags immutable. Production changes belong on main/upstream; do not merge this test wrapper into production. Preserve unrelated user changes and report concrete checks and limitations.
