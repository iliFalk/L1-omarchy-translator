import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Model.js" as Model

// Translator entry point for the bar: one mark, a popout panel, and the IPC
// routes a caller may use.
//
// Click opens the panel; the panel reads the primary selection itself when it
// opens, so no route here has to touch the selection. `translate <text>` hands
// a string in from outside.
BarWidget {
  id: root
  moduleName: "L1-translator"

  // The mark is the plugin's own L1, drawn from the PNG whose ink the bar can
  // show: l1-icon-light.png (light ink) on a dark bar, l1-icon-dark.png (dark
  // ink) on a light one. The `icon`
  // setting still overrides it with a font glyph, for a bar that cannot draw an
  // image or a font that carries a better sign.
  readonly property string iconGlyph: setting("icon", "")
  readonly property bool glyphMark: root.iconGlyph !== ""
  readonly property color markInk: root.bar && root.bar.barForeground !== undefined
    ? root.bar.barForeground : Commons.Color.foreground
  readonly property bool lightInk: Model.isLightInk(root.markInk.r, root.markInk.g, root.markInk.b)
  readonly property url markSource: Qt.resolvedUrl(root.lightInk ? "l1-icon-light.png" : "l1-icon-dark.png")
  // Twelve logical pixels — the shell's own glyph size, so the mark sits level
  // with the icons beside it. Measured on a strip of ink heights 9 to 16, the
  // drawing resolves as L1 from 12 up; heavier marks in this bar read as too
  // large. `markSize` overrides the height.
  readonly property int markSize: {
    var asked = Number(setting("markSize", 0))
    return asked > 0 ? asked : Style.bar.iconSize
  }
  // The mark is not square: its box takes the height `markSize` promises and
  // the width its own ratio gives, so it is painted at the size it was drawn at.
  readonly property real markWidth: Math.round(root.markSize * Model.markAspect())
  readonly property string tooltipLine: panelLoader.item ? panelLoader.item.tooltipLine : ""

  // ---- Panel lifecycle. Bar.findPanelWidget needs open/close/opened on the
  //      bar-widget root, so every route below forwards to the loaded panel.
  readonly property bool opened: panelLoader.item
    ? panelLoader.item.opened === true
    : false

  function open() {
    if (panelLoader.item) panelLoader.item.open()
  }

  function close() {
    if (panelLoader.item) panelLoader.item.close()
  }

  function toggle() {
    if (panelLoader.item) panelLoader.item.toggle()
  }

  function closeForPopoutSwitch() {
    if (panelLoader.item) panelLoader.item.closeForPopoutSwitch()
  }

  readonly property bool popoutSwitchClosing: panelLoader.item
    ? panelLoader.item.popoutSwitchClosing === true
    : false

  function injectPanel() {
    var target = panelLoader.item
    if (!target) return
    if ("bar" in target) target.bar = root.bar
    if ("settings" in target) target.settings = root.settings
    if ("anchorItem" in target) target.anchorItem = button
    if ("hostWidget" in target) target.hostWidget = root
  }

  implicitWidth: root.glyphMark
    ? button.implicitWidth
    : root.markWidth + Style.space(10)
  implicitHeight: button.implicitHeight

  onBarChanged: injectPanel()
  onSettingsChanged: injectPanel()

  Loader {
    id: panelLoader
    active: true
    source: Qt.resolvedUrl("Panel.qml")
    visible: false
    onLoaded: {
      root.injectPanel()
      Qt.callLater(root.injectPanel)
    }
  }

  // ---- A caller hands text in; nothing here reads a selection. The panel
  //      does that on its own when it opens, which keeps this widget free of
  //      clipboard access and of a route that would read the user's selection.
  function translate(value) {
    root.open()
    if (panelLoader.item) panelLoader.item.translate(String(value || ""))
  }

  // No IPC route: the panel is reached through the host route
  // `omarchy-shell shell toggle L1-translator`, which the bar answers itself,
  // and a third-party plugin's own ShellIpc target is not reachable from the
  // CLI here. Nothing in this widget needs a route of its own.

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    // The label stays empty while the image is the mark: the button is the hit
    // area, the tooltip host and the bar's click registration, nothing else.
    text: root.iconGlyph
    keepSpace: true
    tooltipText: root.tooltipLine !== "" ? root.tooltipLine : "Translate · SUPER+Y"

    onPressed: function(buttonCode) {
      if (buttonCode === Qt.LeftButton) root.toggle()
    }
  }

  Image {
    id: mark
    anchors.centerIn: parent
    visible: !root.glyphMark
    source: root.markSource
    sourceSize.width: root.markWidth * 2
    sourceSize.height: root.markSize * 2
    width: root.markWidth
    height: root.markSize
    fillMode: Image.PreserveAspectFit
    smooth: true
  }
}
