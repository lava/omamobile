// SPDX-License-Identifier: MIT
import QtQuick

// Long-press anywhere on the pages: edit mode. Home.qml lays this over the
// pager, above the tiles and widgets, so it sees every press without taking
// any: apps and widgets still get their taps and the pager its swipes, and
// a drag cancels the long press.
//
// Touch and the mouse take separate handlers. A TapHandler here, even a
// passive DragThreshold one, takes a mouse press for itself, and the tile's
// MouseArea under it never saw a click (issue #147). So the TapHandler takes
// touch only, as the phone has always run it, and a mouse or touchpad hold
// is timed from a PointHandler, which only watches.
//
// The same press goes on to move what it landed on: `follow` watches it to
// its end and the home screen carries the item along (itemAt, lift,
// carryTo, letGo), as on Android. Held and let go without moving, edit mode
// stays.
// test/home-mouse drives both.
Item {
  id: hold

  property var home: null
  property bool active: true
  // Seconds, as TapHandler.longPressThreshold.
  property real threshold: 0.5
  // The finger is on something the hold lifted.
  property bool carrying: false

  // What was pressed is looked up first: edit mode's toolbar makes the pages
  // shorter, and another item may lie under the finger then.
  function held() {
    if (!home || !follow.active) return
    var at = follow.point.scenePressPosition
    var item = typeof home.itemAt === "function" ? home.itemAt(at.x, at.y) : null
    // Before requestEdit: it ends `active`, and with it the watching.
    carrying = true
    if (home.requestEdit() !== "editing") { carrying = false; return }
    if (typeof home.tick === "function") home.tick()
    if (item) home.lift(item, at.x, at.y)
    else carrying = false
  }

  PointHandler {
    id: follow
    enabled: hold.active || hold.carrying
    acceptedButtons: Qt.LeftButton
    onPointChanged: if (active && hold.carrying) hold.home.carryTo(point.scenePosition.x, point.scenePosition.y)
    onActiveChanged: {
      if (active || !hold.carrying) return
      hold.carrying = false
      hold.home.letGo()
    }
  }

  TapHandler {
    enabled: hold.active
    acceptedDevices: PointerDevice.TouchScreen
    gesturePolicy: TapHandler.DragThreshold
    longPressThreshold: hold.threshold
    onLongPressed: hold.held()
  }

  PointHandler {
    id: pointer
    enabled: hold.active
    acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad | PointerDevice.Stylus
    acceptedButtons: Qt.LeftButton
    property bool moved: false
    onActiveChanged: {
      moved = false
      if (active) mouseTimer.restart()
      else mouseTimer.stop()
    }
    onPointChanged: {
      if (!active || moved) return
      var d = Qt.styleHints.startDragDistance
      if (Math.abs(point.position.x - point.pressPosition.x) > d
          || Math.abs(point.position.y - point.pressPosition.y) > d) {
        moved = true
        mouseTimer.stop()
      }
    }
  }

  Timer {
    id: mouseTimer
    interval: Math.round(hold.threshold * 1000)
    onTriggered: if (hold.active && pointer.active && !pointer.moved) hold.held()
  }
}
