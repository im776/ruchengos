// Rucheng OS 窗口按钮：浅灰圆形 + 深蓝图标（关闭悬停变红）
import QtQuick 2.0
import org.kde.kwin.decoration 0.1

DecorationButton {
    id: button
    width: 40
    height: 38

    readonly property bool activeWindow: decoration.client.active
    readonly property bool isClose: button.buttonType === DecorationOptions.DecorationButtonClose
    readonly property bool isMaximize: button.buttonType === DecorationOptions.DecorationButtonMaximizeRestore
    readonly property bool isMinimize: button.buttonType === DecorationOptions.DecorationButtonMinimize

    readonly property color circleColor: {
        if (!enabled) return Qt.rgba(1, 1, 1, 0.10);
        if (button.pressed) return isClose ? "#c93a32" : "#c9d2e4";
        if (button.hovered) return isClose ? "#e5484d" : "#f6f8fd";
        return activeWindow ? "#e9edf6" : "#cfd5e2";
    }
    readonly property color glyphColor: {
        if (isClose && (button.hovered || button.pressed)) return "#ffffff";
        if (!enabled) return "#5e6779";
        return activeWindow ? "#17274c" : "#5d6880";
    }

    Rectangle {
        id: bg
        anchors.centerIn: parent
        width: 28
        height: 28
        radius: width / 2
        color: button.circleColor
        border.width: 1
        border.color: (button.isClose && (button.hovered || button.pressed)) ? "transparent" : "#d5dbe7"
        Behavior on color { ColorAnimation { duration: 90 } }
    }

    // 最小化：短横线
    Rectangle {
        visible: button.isMinimize
        anchors.centerIn: parent
        width: 12
        height: 2.4
        radius: 1.2
        color: button.glyphColor
    }

    // 关闭：X
    Item {
        visible: button.isClose
        anchors.centerIn: parent
        width: 12
        height: 12
        Rectangle { width: 13.5; height: 2.4; radius: 1.2; rotation: 45; color: button.glyphColor; anchors.centerIn: parent }
        Rectangle { width: 13.5; height: 2.4; radius: 1.2; rotation: -45; color: button.glyphColor; anchors.centerIn: parent }
    }

    // 最大化：对角双角（与参考图一致）
    Item {
        visible: button.isMaximize && !decoration.client.maximized
        anchors.centerIn: parent
        width: 12
        height: 12
        Rectangle { width: 6.5; height: 2.2; radius: 1.1; color: button.glyphColor; anchors { right: parent.right; top: parent.top } }
        Rectangle { width: 2.2; height: 6.5; radius: 1.1; color: button.glyphColor; anchors { right: parent.right; top: parent.top } }
        Rectangle { width: 6.5; height: 2.2; radius: 1.1; color: button.glyphColor; anchors { left: parent.left; bottom: parent.bottom } }
        Rectangle { width: 2.2; height: 6.5; radius: 1.1; color: button.glyphColor; anchors { left: parent.left; bottom: parent.bottom } }
    }

    // 还原：两个重叠方框
    Item {
        visible: button.isMaximize && decoration.client.maximized
        anchors.centerIn: parent
        width: 12
        height: 12
        Rectangle {
            x: 0; y: 2.5; width: 9; height: 8
            radius: 1.5; color: "transparent"
            border.width: 2.0; border.color: button.glyphColor
        }
        Rectangle {
            x: 2.5; y: 0; width: 9; height: 8
            radius: 1.5; color: button.circleColor
            border.width: 2.0; border.color: button.glyphColor
        }
    }
}
