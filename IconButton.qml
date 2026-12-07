import QtQuick
import qs.Commons
import qs.Commons as Commons

// One icon target for the whole panel: the frame, its hover and pressed fill,
// the glyph, the glyph's optical offset and the click. Every icon in this
// plugin is one of these, so a frame cannot drift in size, in inset or in
// alignment from one row to the next.
//
// A framed button draws the box that carries the hover state. A bare one draws
// the glyph only and still takes the click.
Item {
  id: button

  property string glyph: ""
  // Shown instead of `glyph` while `active` is true: the check mark that
  // answers a copy, the crossed eye that says the key is readable.
  property string activeGlyph: ""
  property bool active: false
  property bool framed: true

  // The square the frame occupies, and the box the glyph is centred in. The
  // caller sets both from one panel-wide token, so two buttons in one column
  // cannot differ.
  property int boxSide: Style.spacing.controlHeight
  property int glyphSide: Math.ceil(Style.font.subtitle * 1.4)
  property int glyphOffsetX: -2
  property int glyphOffsetY: 0
  property int glyphSize: Style.font.subtitle
  property string fontFamily: Style.font.family

  // Two states only: at rest, and under the pointer or active.
  property color glyphColor: Commons.Color.foreground
  property color idleColor: Util.alpha(Commons.Color.foreground, 0.7)

  signal clicked()

  implicitWidth: framed ? boxSide : glyphSide
  implicitHeight: framed ? boxSide : glyphSide
  width: implicitWidth
  height: implicitHeight

  Rectangle {
    id: frame
    anchors.fill: parent
    visible: button.framed
    radius: Style.cornerRadius
    color: hover.pressed ? Style.pressedFill
      : (hover.containsMouse ? Style.hoverFill : Style.normalFill)
    border.width: Style.normalBorderWidth
    border.color: hover.containsMouse ? Style.hoverBorderColor : Style.normalBorderColor
  }

  Text {
    id: label
    anchors.centerIn: parent
    anchors.horizontalCenterOffset: button.glyphOffsetX
    anchors.verticalCenterOffset: button.glyphOffsetY
    width: button.glyphSide
    height: button.glyphSide
    horizontalAlignment: Text.AlignHCenter
    verticalAlignment: Text.AlignVCenter
    text: (button.active && button.activeGlyph !== "") ? button.activeGlyph : button.glyph
    textFormat: Text.PlainText
    color: (button.active || hover.containsMouse || hover.pressed)
      ? button.glyphColor : button.idleColor
    font.family: button.fontFamily
    font.pixelSize: button.glyphSize
  }

  MouseArea {
    id: hover
    anchors.fill: parent
    hoverEnabled: true
    cursorShape: Qt.PointingHandCursor
    onClicked: button.clicked()
  }
}
