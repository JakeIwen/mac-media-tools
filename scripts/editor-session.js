"use strict";

// Both short-lived editors use the same fragment-token and JSON request contract.
const EditorSession = (() => {
  const token = location.hash.slice(1) || sessionStorage.getItem("editorToken") || "";
  if (token) sessionStorage.setItem("editorToken", token);
  history.replaceState(null, "", location.pathname);

  async function api(path, value) {
    const response = await fetch(path, {
      method: value === undefined ? "GET" : "POST",
      headers: { "X-Editor-Token": token, "Content-Type": "application/json" },
      body: value === undefined ? undefined : JSON.stringify(value),
    });
    const result = await response.json();
    if (!response.ok) throw Error(result.error || "Request failed");
    return result;
  }

  return { token, api };
})();
