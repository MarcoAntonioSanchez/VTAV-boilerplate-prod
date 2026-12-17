// Starts the built VTAV server and stops it cleanly when the platform sends
// SIGTERM, so a deployment does not cut requests in progress.
process.env.ASTRO_NODE_AUTOSTART = "disabled";

const { startServer } = await import("./dist/server/entry.mjs");

// Containers usually wait 10 seconds before killing the process.
const SHUTDOWN_TIMEOUT_MS = 8_000;

const { server, done } = startServer();

done.catch((error) => {
  console.error(error);
  process.exit(1);
});

for (const signal of ["SIGINT", "SIGTERM"]) {
  process.once(signal, () => {
    console.info(`Stopping VTAV server (${signal})`);

    // Stops accepting connections and waits for active requests to finish.
    server.server.close();
    server.server.closeIdleConnections();

    setTimeout(() => {
      console.warn("Closing remaining connections after the shutdown timeout");
      void server.stop();
    }, SHUTDOWN_TIMEOUT_MS).unref();
  });
}
