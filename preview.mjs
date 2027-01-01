import { createServer } from "node:http";
import { once } from "node:events";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root = path.resolve("out");
const mime = {
  ".css": "text/css", ".js": "text/javascript", ".woff2": "font/woff2",
  ".html": "text/html; charset=utf-8", ".txt": "text/plain; charset=utf-8",
  ".png": "image/png", ".ico": "image/x-icon", ".svg": "image/svg+xml"
};
async function serve(req, res) {
  try {
    const url = new URL(req.url, "http://localhost");
    const name = decodeURIComponent(url.pathname);
    if (name === "/docs") {
      res.writeHead(308, { Location: "/docs/" + url.search }).end();
      return;
    }
    const file = path.resolve(root, "." + name + (name.endsWith("/") ? "index.html" : ""));
    if (!file.startsWith(root + path.sep)) throw Error("Invalid path");
    const data = await readFile(file);
    res.writeHead(200, { "Content-Type": mime[path.extname(file)] || "application/octet-stream" });
    res.end(data);
  } catch {
    res.writeHead(404).end("Not found");
  }
}

// Keep Playwright's server in-process so teardown also works on Windows.
async function start(port) {
  const server = createServer(serve);
  server.listen(port, "127.0.0.1");
  await once(server, "listening");
  return () => new Promise((resolve, reject) => {
    server.close(error => error ? reject(error) : resolve());
    server.closeAllConnections();
  });
}

export default function globalSetup(config) {
  return start(Number(new URL(config.projects[0].use.baseURL).port));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await start(Number(process.env.PORT || 4317));
  console.log("Clavre preview ready");
}
