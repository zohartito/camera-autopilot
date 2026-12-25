const { resolveBackendUrl, serverConfigFor } = require("./scripts/backend_config.cjs");

const backend = resolveBackendUrl();

/** @type {import('@capacitor/cli').CapacitorConfig} */
const config = {
  appId: "com.zohar.autopilot",
  appName: "Autopilot",
  webDir: "../backend/web",
  // Capacitor 9 sync turns server.cleartext into cleartext for every Android host.
  // Loopback HTTP is allowed by network_security_config.xml; iOS uses ATS instead.
  server: { ...serverConfigFor(backend.url), cleartext: false },
  ios: {
    contentInset: "never",
  },
  android: {
    // AutopilotMedia.safeArea reports system bars. Emulator HTTP is adb reverse to loopback.
  },
};

module.exports = config;
