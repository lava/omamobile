// SPDX-License-Identifier: MIT
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import qs.Commons
import qs.Commons as Commons

// A ringing alarm in the shell: one full-screen window on the overlay layer,
// allowed over the lock by hypr/phone.lua (above_lock 2). omalarmd rings and
// lights the screen; `omalarm watch` reports, and its --card says that what
// rings is shown here, so that the Clock app isn't opened as well. The card
// snoozes and dismisses by a full slide, and offers nothing else: the lock
// stays put. RingCard.qml and Slide.qml are Omalarm's own (app/qml).
Item {
  id: root

  // Injected by the host.
  property var shell: null
  property var manifest: null

  property var ringing: []
  property double nowMs: Date.now()
  property double startedMs: 0

  function open(payloadJson) {}
  function close() {}

  // `shell call omamobile.alarm state ''`, for tests and debugging.
  function state() { return JSON.stringify({ ringing: ringing.length, watcher: watch.running }) }

  function each(verb, ids) { for (var i = 0; i < ids.length; i++) Quickshell.execDetached(["omalarm", verb, ids[i]]) }

  Process {
    id: watch
    command: ["omalarm", "watch", "--card"]
    running: true
    onStarted: root.startedMs = Date.now()
    stdout: SplitParser {
      onRead: function(line) {
        try {
          var s = JSON.parse(line)
          root.nowMs = Date.now()
          root.ringing = (s.ringing || []).filter(function(r) { return r.state === "ringing" })
        } catch (e) {}
      }
    }
    onRunningChanged: if (!running) { root.ringing = []; restart.restart() }
  }

  // Seldom where omalarm isn't installed, soon where it was running.
  Timer {
    id: restart
    interval: Date.now() - root.startedMs < 5000 || root.startedMs === 0 ? 60000 : 2000
    onTriggered: watch.running = true
  }
  Timer {
    interval: 1000
    repeat: true
    running: root.ringing.length > 0
    onTriggered: root.nowMs = Date.now()
  }

  PanelWindow {
    visible: root.ringing.length > 0
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    WlrLayershell.namespace: "omamobile-alarm"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    RingCard {
      anchors.fill: parent
      ringing: root.ringing
      now: root.nowMs
      background: Commons.Color.background
      foreground: Commons.Color.foreground
      accent: Commons.Color.accent
      inkOnAccent: Commons.Color.background
      fontFamily: Style.font.family
      onSnooze: function(ids) { root.each("snooze", ids) }
      onDismiss: function(ids) { root.each("dismiss", ids) }
    }
  }
}
