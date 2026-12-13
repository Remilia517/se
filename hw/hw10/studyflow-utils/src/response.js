/** Create a JSON Response, suitable for Node.js and Cloudflare Workers. */
export function jsonResponse(data, status = 200, headers = {}) {
  const responseHeaders = new Headers(headers);
  responseHeaders.set("Content-Type", "application/json; charset=utf-8");
  responseHeaders.set("Cache-Control", "no-store");

  return new Response(JSON.stringify(data), {
    status,
    headers: responseHeaders
  });
}
