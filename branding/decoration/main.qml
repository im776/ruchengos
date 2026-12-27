// Rucheng OS window decoration — Win11 风格圆角圆形按钮（最小化 / 最大化 / 关闭）
import QtQuick 2.0
import org.kde.kwin.decoration 0.1

Decoration {
    id: root
    alpha: false

    readonly property bool active: decoration.client.active
    readonly property bool maximized: decoration.client.maximized
    readonly property int titleHeight: 40
    readonly property bool lightBar: (0.2126 * options.titleBarColor.r + 0.7152 * options.titleBarColor.g + 0.0722 * options.titleBarColor.b) > 0.5
    readonly property color barColor: active ? options.titleBarColor : Qt.darker(options.titleBarColor, 1.12)
    readonly property color titleColor: lightBar ? (active ? "#1c232e" : "#7a8494") : (active ? "#dbe5f8" : "#7d889c")

    ColorHelper { id: colorHelper }
    DecorationOptions { id: options; deco: decoration }

    Rectangle {
        anchors.fill: parent
        color: root.barColor

        Rectangle {
            id: titleBar
            anchors { left: parent.left; right: parent.right; top: parent.top }
            height: root.titleHeight
            color: "transparent"

            Rectangle {
                anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                height: 1
                color: root.lightBar ? "#22000000" : "#33000000"
            }

            Text {
                id: caption
                anchors {
                    left: parent.left
                    right: rightGroup.left
                    verticalCenter: parent.verticalCenter
                    leftMargin: 16
                    rightMargin: 8
                }
                text: decoration.client.caption
                color: root.titleColor
                font.pixelSize: 13
                elide: Text.ElideRight
                renderType: Text.NativeRendering
            }

            ButtonGroup {
                id: rightGroup
                spacing: 2
                explicitSpacer: 36
                height: childrenRect.height
                minimizeButton: minimizeButtonComponent
                maximizeButton: maximizeButtonComponent
                closeButton: closeButtonComponent
                buttons: options.titleButtonsRight
                anchors {
                    right: parent.right
                    rightMargin: 8
                    verticalCenter: parent.verticalCenter
                }
            }
        }

        Component.onCompleted: {
            decoration.installTitleItem(titleBar);
        }
    }

    Component {
        id: minimizeButtonComponent
        RuchengButton {
            objectName: "minimizeButton"
            buttonType: DecorationOptions.DecorationButtonMinimize
        }
    }
    Component {
        id: maximizeButtonComponent
        RuchengButton {
            objectName: "maximizeButton"
            buttonType: DecorationOptions.DecorationButtonMaximizeRestore
        }
    }
    Component {
        id: closeButtonComponent
        RuchengButton {
            objectName: "closeButton"
            buttonType: DecorationOptions.DecorationButtonClose
        }
    }

    Component.onCompleted: {
        borders.setBorders(4);
        borders.setTitle(root.titleHeight);
        maximizedBorders.setTitle(root.titleHeight);
        extendedBorders.setAllBorders(0);
    }
}
