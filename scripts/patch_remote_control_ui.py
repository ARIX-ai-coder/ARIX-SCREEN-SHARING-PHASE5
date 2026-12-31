from pathlib import Path

path = Path("ARIX_SCREEN_SHARING/web/app.js")
source = path.read_text(encoding="utf-8")

old = '''      if (m.type === "control_granted") { S.controlGranted = true; $("controlState").textContent = "Approved on phone · click video to tap · wheel to scroll"; }
      else if (m.type === "control_denied" || m.type === "control_revoked") { S.controlGranted = false; $("controlState").textContent = m.detail || "Control not active"; }
    };
    event.channel.onclose = () => { S.controlGranted = false; $("controlState").textContent = "Control disconnected"; };'''
new = '''      if (m.type === "control_granted") {
        clearTimeout(S.controlRequestTimer);
        S.controlGranted = true; S.controlRequested = false;
        $("requestControl").disabled = true;
        $("requestControl").textContent = "Control approved";
        $("controlTools").classList.remove("hidden");
        $("controlState").textContent = "Approved on phone · click the live screen to tap · wheel to scroll";
      } else if (m.type === "control_denied" || m.type === "control_revoked") {
        clearTimeout(S.controlRequestTimer);
        S.controlGranted = false; S.controlRequested = false;
        $("requestControl").disabled = false;
        $("requestControl").textContent = "Request phone control →";
        $("controlTools").classList.add("hidden");
        $("controlState").textContent = m.detail || (m.type === "control_denied" ? "Request denied on phone." : "Control revoked on phone.");
      }
    };
    event.channel.onclose = () => {
      clearTimeout(S.controlRequestTimer);
      S.controlGranted = false; S.controlRequested = false;
      $("requestControl").disabled = false;
      $("requestControl").textContent = "Request phone control →";
      $("controlTools").classList.add("hidden");
      $("controlState").textContent = "Control disconnected";
    };'''
if old not in source: raise SystemExit("Expected channel handler not found; patch aborted.")
source = source.replace(old, new, 1)

old = '''function requestControl() {
  if (!S.controlChannel || S.controlChannel.readyState !== "open") { $("controlState").textContent = "Secure control channel is not ready yet."; return; }
  S.controlRequested = true;
  S.controlChannel.send(JSON.stringify({ type: "request_control" }));
  $("controlState").textContent = "Request sent. Approve it on your phone.";
  $("controlTools").classList.remove("hidden");
}'''
new = '''function requestControl() {
  if (S.controlGranted || S.controlRequested) return;
  if (!S.controlChannel || S.controlChannel.readyState !== "open") { $("controlState").textContent = "Secure control channel is not ready yet."; return; }
  S.controlRequested = true;
  $("requestControl").disabled = true;
  $("requestControl").textContent = "Waiting for phone approval…";
  $("controlTools").classList.add("hidden");
  $("controlState").textContent = "Request sent. Review and approve it on the phone.";
  S.controlChannel.send(JSON.stringify({ type: "request_control" }));
  clearTimeout(S.controlRequestTimer);
  S.controlRequestTimer = setTimeout(() => {
    if (!S.controlRequested || S.controlGranted) return;
    S.controlRequested = false;
    $("requestControl").disabled = false;
    $("requestControl").textContent = "Request phone control →";
    $("controlState").textContent = "No response from the phone. You can request again.";
  }, 30000);
}'''
if old not in source: raise SystemExit("Expected requestControl function not found; patch aborted.")
source = source.replace(old, new, 1)

old = 'controlChannel: null, controlGranted: false, controlRequested: false, targetBitrate: 2500000,'
new = 'controlChannel: null, controlGranted: false, controlRequested: false, controlRequestTimer: null, targetBitrate: 2500000,'
if old not in source: raise SystemExit("Expected state declaration not found; patch aborted.")
source = source.replace(old, new, 1)

old = 'S.controlChannel = null; S.controlGranted = false; S.controlRequested = false;'
new = 'clearTimeout(S.controlRequestTimer); S.controlRequestTimer = null;\n  S.controlChannel = null; S.controlGranted = false; S.controlRequested = false;\n  if ($("requestControl")) { $("requestControl").disabled = false; $("requestControl").textContent = "Request phone control →"; }\n  if ($("controlTools")) $("controlTools").classList.add("hidden");'
if old not in source: raise SystemExit("Expected peer reset not found; patch aborted.")
source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("Patched remote-control request lifecycle safely.")