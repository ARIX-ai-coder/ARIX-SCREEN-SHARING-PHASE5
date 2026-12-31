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


# Add deliberate, consent-gated drag gestures and visible ARIX Fluid pointer feedback.
access_path = Path("ARIX_SCREEN_SHARING/android/app/src/main/java/com/arix/screenshare/RemoteControlAccessibilityService.kt")
access = access_path.read_text(encoding="utf-8")
anchor = '''    fun insertText(value: String): Boolean {'''
drag = '''    fun drag(nx: Double, ny: Double, endX: Double, endY: Double, durationMs: Long): Boolean {
        if (nx !in 0.0..1.0 || ny !in 0.0..1.0 || endX !in 0.0..1.0 || endY !in 0.0..1.0) return false
        if (durationMs !in 100L..1200L) return false
        val (w, h) = screenSize()
        val path = Path().apply {
            moveTo((nx * w).toFloat(), (ny * h).toFloat())
            lineTo((endX * w).toFloat(), (endY * h).toFloat())
        }
        val stroke = GestureDescription.StrokeDescription(path, 0, durationMs)
        return dispatchGesture(GestureDescription.Builder().addStroke(stroke).build(), null, null)
    }

'''
if "fun drag(nx:" not in access:
    if anchor not in access: raise SystemExit("Accessibility insertion point missing")
    access = access.replace(anchor, drag + anchor, 1)
access_path.write_text(access, encoding="utf-8")

service_path = Path("ARIX_SCREEN_SHARING/android/app/src/main/java/com/arix/screenshare/ScreenShareService.kt")
service = service_path.read_text(encoding="utf-8")
old = '''    @Volatile private var controlApproved = false
    @Volatile private var controlChannel: DataChannel? = null'''
new = '''    @Volatile private var controlApproved = false
    @Volatile private var controlRequestPending = false
    @Volatile private var controlChannel: DataChannel? = null'''
if old in service: service = service.replace(old, new, 1)
elif "controlRequestPending" not in service: raise SystemExit("Control state insertion point missing")

old = '''            controlApproved = false
            val dc = pc.createDataChannel("arix-control", DataChannel.Init())'''
new = '''            controlApproved = false
            controlRequestPending = false
            val dc = pc.createDataChannel("arix-control", DataChannel.Init())'''
if old in service: service = service.replace(old, new, 1)
elif "controlRequestPending = false\n            val dc" not in service: raise SystemExit("Negotiation reset insertion point missing")

old = '''                    "request_control" -> main.post { showControlRequestNotification() }'''
new = '''                    "request_control" -> main.post {
                        if (!stopping && !controlApproved && !controlRequestPending) {
                            controlRequestPending = true
                            showControlRequestNotification()
                        }
                    }'''
if old in service: service = service.replace(old, new, 1)
elif "controlRequestPending = true" not in service: raise SystemExit("Request handler insertion point missing")

old = '''                    "scroll" -> if (controlApproved) main.post {
                        RemoteControlAccessibilityService.instance?.scroll(msg.optDouble("x", -1.0), msg.optDouble("y", -1.0), msg.optBoolean("down", true))
                    }
                    "text" -> if (controlApproved) main.post {'''
new = '''                    "scroll" -> if (controlApproved) main.post {
                        RemoteControlAccessibilityService.instance?.scroll(msg.optDouble("x", -1.0), msg.optDouble("y", -1.0), msg.optBoolean("down", true))
                    }
                    "drag" -> if (controlApproved) main.post {
                        RemoteControlAccessibilityService.instance?.drag(
                            msg.optDouble("x", -1.0), msg.optDouble("y", -1.0),
                            msg.optDouble("endX", -1.0), msg.optDouble("endY", -1.0),
                            msg.optLong("durationMs", 350L).coerceIn(100L, 1200L)
                        )
                    }
                    "text" -> if (controlApproved) main.post {'''
if old in service: service = service.replace(old, new, 1)
elif '"drag" -> if (controlApproved)' not in service: raise SystemExit("Drag dispatch insertion point missing")

old = '''    private fun approveRemoteControl() {
        if (stopping || sender?.peer?.iceConnectionState() !in setOf(PeerConnection.IceConnectionState.CONNECTED, PeerConnection.IceConnectionState.COMPLETED)) {'''
new = '''    private fun approveRemoteControl() {
        if (!controlRequestPending) return
        if (stopping || sender?.peer?.iceConnectionState() !in setOf(PeerConnection.IceConnectionState.CONNECTED, PeerConnection.IceConnectionState.COMPLETED)) {'''
if old in service: service = service.replace(old, new, 1)
elif "private fun approveRemoteControl() {\n        if (!controlRequestPending)" not in service: raise SystemExit("Approval guard insertion point missing")

old = '''        controlApproved = true
        sendControlMessage("control_granted")'''
new = '''        controlRequestPending = false
        controlApproved = true
        sendControlMessage("control_granted")'''
if old in service: service = service.replace(old, new, 1)
elif "controlRequestPending = false\n        controlApproved = true" not in service: raise SystemExit("Approval state insertion point missing")

old = '''    private fun denyRemoteControl() {
        controlApproved = false'''
new = '''    private fun denyRemoteControl() {
        controlRequestPending = false
        controlApproved = false'''
if old in service: service = service.replace(old, new, 1)
elif "private fun denyRemoteControl() {\n        controlRequestPending = false" not in service: raise SystemExit("Deny state insertion point missing")

old = '''    private fun revokeRemoteControl(reason: String) {
        controlApproved = false'''
new = '''    private fun revokeRemoteControl(reason: String) {
        controlRequestPending = false
        controlApproved = false'''
if old in service: service = service.replace(old, new, 1)
elif "private fun revokeRemoteControl(reason: String) {\n        controlRequestPending = false" not in service: raise SystemExit("Revoke state insertion point missing")

service_path.write_text(service, encoding="utf-8")

# Make pointer drags distinct from taps; show the ARIX Fluid cursor only as visible feedback.
web_path = Path("ARIX_SCREEN_SHARING/web/app.js")
web = web_path.read_text(encoding="utf-8")
old = '''screenInputLayer.addEventListener("pointermove", e => {
  moveTouchPointer(e.clientX, e.clientY, false);
});
screenInputLayer.addEventListener("pointerdown", e => {
  moveTouchPointer(e.clientX, e.clientY, true);
});
screenInputLayer.addEventListener("click", e => {
  moveTouchPointer(e.clientX, e.clientY, true);
  if (!S.controlGranted) return;
  const point = mapVideoPoint($("remoteVideo"), e.clientX, e.clientY);
  if (point) sendControl({ type: "tap", ...point });
});'''
new = '''let fluidStart = null;
let suppressFluidClick = false;
screenInputLayer.addEventListener("pointermove", e => {
  moveTouchPointer(e.clientX, e.clientY, !!fluidStart);
});
screenInputLayer.addEventListener("pointerdown", e => {
  moveTouchPointer(e.clientX, e.clientY, true);
  fluidStart = { x: e.clientX, y: e.clientY, at: performance.now(), id: e.pointerId };
  try { screenInputLayer.setPointerCapture(e.pointerId); } catch (_) {}
});
screenInputLayer.addEventListener("pointerup", e => {
  if (!fluidStart || fluidStart.id !== e.pointerId) return;
  const start = fluidStart;
  fluidStart = null;
  const distance = Math.hypot(e.clientX - start.x, e.clientY - start.y);
  if (!S.controlGranted || distance < 9) return;
  const a = mapVideoPoint($("remoteVideo"), start.x, start.y);
  const b = mapVideoPoint($("remoteVideo"), e.clientX, e.clientY);
  if (a && b) {
    suppressFluidClick = true;
    sendControl({ type: "drag", ...a, endX: b.x, endY: b.y, durationMs: Math.max(120, Math.min(1200, Math.round(performance.now() - start.at))) });
    setTimeout(() => { suppressFluidClick = false; }, 0);
  }
});
screenInputLayer.addEventListener("pointercancel", () => { fluidStart = null; });
screenInputLayer.addEventListener("click", e => {
  moveTouchPointer(e.clientX, e.clientY, true);
  if (suppressFluidClick || !S.controlGranted) return;
  const point = mapVideoPoint($("remoteVideo"), e.clientX, e.clientY);
  if (point) sendControl({ type: "tap", ...point });
});'''
if old not in web: raise SystemExit("Pointer event block not found; drag patch aborted")
web = web.replace(old, new, 1)
web_path.write_text(web, encoding="utf-8")
print("Added consent-gated drag gestures, duplicate-request guard, and ARIX Fluid pointer feedback.")



# Give the remote cursor an explicit ARIX Fluid identity and explain drag support.
const_style_path = Path("ARIX_SCREEN_SHARING/web/styles.css")
css = const_style_path.read_text(encoding="utf-8")
if ".touch-pointer" in css and "ARIX Fluid" not in css:
    css += '''
/* ARIX Fluid: visible pointer feedback for the operator; never a hidden phone overlay. */
.touch-pointer::after {
  content: "ARIX FLUID";
  position: absolute;
  left: 15px;
  top: -9px;
  color: #e7c16e;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: .12em;
  white-space: nowrap;
  text-shadow: 0 1px 5px #000;
  pointer-events: none;
}
.touch-pointer {
  box-shadow: 0 0 0 5px rgba(226, 184, 91, .12), 0 0 22px rgba(226, 184, 91, .5);
}
'''
    const_style_path.write_text(css, encoding="utf-8")

html_path = Path("ARIX_SCREEN_SHARING/web/index.html")
html = html_path.read_text(encoding="utf-8")
html = html.replace(
    "Approved · click the live screen to tap · use the wheel to scroll",
    "Approved · tap, drag, and scroll the live screen · ARIX Fluid shows your pointer",
    1
)
html_path.write_text(html, encoding="utf-8")
print("Added visible ARIX Fluid cursor label and clear drag guidance.")



# Expire unanswered phone-side requests and ignore messages from stale data channels.
service_path = Path("ARIX_SCREEN_SHARING/android/app/src/main/java/com/arix/screenshare/ScreenShareService.kt")
service = service_path.read_text(encoding="utf-8")
if "private var controlRequestTimeout: Runnable? = null" not in service:
    service = service.replace(
        "    @Volatile private var controlRequestPending = false\n    @Volatile private var controlChannel: DataChannel? = null",
        "    @Volatile private var controlRequestPending = false\n    private var controlRequestTimeout: Runnable? = null\n    @Volatile private var controlChannel: DataChannel? = null",
        1
    )
    service = service.replace(
        '''                    "request_control" -> main.post {
                        if (!stopping && !controlApproved && !controlRequestPending) {
                            controlRequestPending = true
                            showControlRequestNotification()
                        }
                    }''',
        '''                    "request_control" -> main.post {
                        if (!stopping && !controlApproved && !controlRequestPending && channel === controlChannel) {
                            controlRequestPending = true
                            showControlRequestNotification()
                            clearControlRequestTimeout()
                            val timeout = Runnable {
                                if (controlRequestPending) {
                                    controlRequestPending = false
                                    sendControlMessage("control_denied", "Phone approval request expired. Request again.")
                                    (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).cancel(CONTROL_NOTIFICATION_ID)
                                }
                            }
                            controlRequestTimeout = timeout
                            main.postDelayed(timeout, 30_000L)
                        }
                    }''',
        1
    )
    service = service.replace(
        '''            override fun onStateChange() {
                if (channel.state() == DataChannel.State.CLOSED) revokeRemoteControl("Control channel closed")
            }
            override fun onMessage(buffer: DataChannel.Buffer) {
                if (buffer.binary || buffer.data.remaining() > 4096) return''',
        '''            override fun onStateChange() {
                if (channel === controlChannel && channel.state() == DataChannel.State.CLOSED) revokeRemoteControl("Control channel closed")
            }
            override fun onMessage(buffer: DataChannel.Buffer) {
                if (channel !== controlChannel || buffer.binary || buffer.data.remaining() > 4096) return''',
        1
    )
    service = service.replace(
        '''    private fun approveRemoteControl() {
        if (!controlRequestPending) return''',
        '''    private fun approveRemoteControl() {
        if (!controlRequestPending) return
        clearControlRequestTimeout()''',
        1
    )
    service = service.replace(
        '''    private fun denyRemoteControl() {
        controlRequestPending = false''',
        '''    private fun denyRemoteControl() {
        clearControlRequestTimeout()
        controlRequestPending = false''',
        1
    )
    service = service.replace(
        '''    private fun revokeRemoteControl(reason: String) {
        controlRequestPending = false''',
        '''    private fun revokeRemoteControl(reason: String) {
        clearControlRequestTimeout()
        controlRequestPending = false''',
        1
    )
    marker = '''    private fun revokeRemoteControl(reason: String) {'''
    helper = '''    private fun clearControlRequestTimeout() {
        controlRequestTimeout?.let { main.removeCallbacks(it) }
        controlRequestTimeout = null
    }

'''
    if marker not in service: raise SystemExit("Revoke helper insertion point missing")
    service = service.replace(marker, helper + marker, 1)
    service_path.write_text(service, encoding="utf-8")
    print("Added phone-side request expiry and stale-channel input isolation.")
else:
    print("Phone-side request expiry already present; no duplicate patch.")



# A late approval must not leave a dead pending request behind.
service_path = Path("ARIX_SCREEN_SHARING/android/app/src/main/java/com/arix/screenshare/ScreenShareService.kt")
service = service_path.read_text(encoding="utf-8")
old = '''    private fun approveRemoteControl() {
        if (!controlRequestPending) return
        clearControlRequestTimeout()
        if (stopping || sender?.peer?.iceConnectionState() !in setOf(PeerConnection.IceConnectionState.CONNECTED, PeerConnection.IceConnectionState.COMPLETED)) {
            sendControlMessage("control_denied", "No active connected session")
            return
        }
        if (controlChannel?.state() != DataChannel.State.OPEN) {
            sendControlMessage("control_denied", "Control channel is not ready")
            return
        }
        if (RemoteControlAccessibilityService.instance == null) {
            sendControlMessage("control_denied", "Enable ARIX accessibility service first")
            return
        }
        controlRequestPending = false
        controlApproved = true'''
new = '''    private fun approveRemoteControl() {
        if (!controlRequestPending) return
        val failure = when {
            stopping || sender?.peer?.iceConnectionState() !in setOf(PeerConnection.IceConnectionState.CONNECTED, PeerConnection.IceConnectionState.COMPLETED) -> "No active connected session"
            controlChannel?.state() != DataChannel.State.OPEN -> "Control channel is not ready"
            RemoteControlAccessibilityService.instance == null -> "Enable ARIX accessibility service first"
            else -> null
        }
        if (failure != null) {
            clearControlRequestTimeout()
            controlRequestPending = false
            sendControlMessage("control_denied", failure)
            (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).cancel(CONTROL_NOTIFICATION_ID)
            return
        }
        clearControlRequestTimeout()
        controlRequestPending = false
        controlApproved = true'''
if old in service:
    service = service.replace(old, new, 1)
elif "val failure = when {" not in service:
    raise SystemExit("Approval validation block not found; patch aborted")
service_path.write_text(service, encoding="utf-8")
